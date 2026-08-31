"""
╔══════════════════════════════════════════════════════════════════════╗
║          PAYROLL ANOMALY DETECTION SYSTEM  v1.0                     ║
║     AI-Powered Payroll Fraud & Error Detection Tool                 ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import random
from datetime import datetime, timedelta
import math
import os
import io
import streamlit as st

RISK_COLORS = {"LOW": "#27ae60", "MEDIUM": "#f39c12", "HIGH": "#e67e22", "CRITICAL": "#c0392b"}

DEPARTMENTS = {
    "Engineering": {
        "positions": ["Software Engineer", "Senior Engineer", "Tech Lead", "QA Engineer", "DevOps Engineer"],
        "salary_range": (5500, 15000),
    },
    "Sales": {
        "positions": ["Sales Rep", "Account Exec", "Sales Manager", "Business Dev Rep"],
        "salary_range": (4000, 12000),
    },
    "Finance": {
        "positions": ["Accountant", "Financial Analyst", "Sr Accountant", "Finance Manager"],
        "salary_range": (5000, 14000),
    },
    "Human Resources": {
        "positions": ["HR Coordinator", "HR Specialist", "Recruiter", "HR Manager"],
        "salary_range": (4000, 11000),
    },
    "Marketing": {
        "positions": ["Marketing Specialist", "Content Writer", "SEO Analyst", "Marketing Manager"],
        "salary_range": (4000, 10000),
    },
    "Operations": {
        "positions": ["Operations Analyst", "Project Coordinator", "Office Manager", "Ops Manager"],
        "salary_range": (3500, 9000),
    },
}

FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
    "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Christopher", "Karen", "Charles", "Lisa", "Daniel", "Nancy",
    "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
    "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
    "Kenneth", "Dorothy", "Kevin", "Carol", "Brian", "Amanda", "George", "Melissa",
    "Timothy", "Deborah", "Ronald", "Stephanie", "Edward", "Rebecca", "Jason", "Sharon",
    "Jeffrey", "Laura", "Ryan", "Cynthia", "Jacob", "Kathleen", "Gary", "Amy",
    "Nicholas", "Angela", "Eric", "Shirley", "Jonathan", "Anna", "Stephen", "Brenda",
    "Larry", "Pamela", "Justin", "Emma", "Scott", "Nicole", "Brandon", "Helen",
    "Benjamin", "Samantha", "Samuel", "Katherine", "Raymond", "Christine", "Gregory", "Debra",
    "Frank", "Rachel", "Alexander", "Carolyn", "Patrick", "Janet", "Jack", "Catherine",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
    "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell",
    "Mitchell", "Carter", "Roberts", "Phillips", "Evans", "Turner", "Diaz", "Parker",
    "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy",
    "Cook", "Rogers", "Gutierrez", "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey",
    "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox", "Ward", "Richardson",
    "Watson", "Brooks", "Chavez", "Wood", "James", "Bennett", "Gray", "Mendoza",
    "Ruiz", "Hughes", "Price", "Alvarez", "Castillo", "Sanders", "Patel", "Myers",
    "Long", "Ross", "Foster", "Jimenez", "Powell",
]

BANKS = [
    "First National Bank", "Chase Bank", "Bank of America", "Wells Fargo",
    "Citibank", "Capital One", "TD Bank", "US Bank", "PNC Bank", "Regions Bank",
]


class PayrollDataGenerator:
    """Generates realistic synthetic payroll data with planted anomalies."""

    def __init__(self, seed=42):
        random.seed(seed)
        np.random.seed(seed)
        self.used_names = set()

    def _unique_name(self):
        while True:
            name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
            if name not in self.used_names:
                self.used_names.add(name)
                return name

    def _random_bank(self):
        bank = random.choice(BANKS)
        acct = "".join([str(random.randint(0, 9)) for _ in range(4)]) + "****"
        acct += "".join([str(random.randint(0, 9)) for _ in range(4)])
        return bank, acct

    def generate_employees(self, n=80):
        """Generate employee HR records."""
        dept_list = list(DEPARTMENTS.keys())
        employees = []
        manager_ids = []

        for i in range(1, n + 1):
            dept = random.choice(dept_list)
            dept_info = DEPARTMENTS[dept]
            position = random.choice(dept_info["positions"])
            is_manager = "Manager" in position or "Lead" in position
            salary_low, salary_high = dept_info["salary_range"]
            base_salary = round(random.uniform(salary_low, salary_high), 2)
            hourly_rate = round(base_salary / 173.33, 2)
            pay_type = random.choices(["Salaried", "Hourly"], weights=[0.7, 0.3])[0]

            hire_year = random.randint(2018, 2024)
            hire_month = random.randint(1, 12)
            hire_date = datetime(hire_year, hire_month, random.randint(1, 28))

            termination_date = None
            employment_status = "Active"
            if random.random() < 0.1:
                term_month = random.randint(1, 12)
                term_year = 2024 if hire_year < 2024 else hire_year
                if term_year > hire_year or (term_year == hire_year and term_month > hire_month):
                    termination_date = datetime(term_year, term_month, random.randint(1, 28))
                    employment_status = "Terminated"

            bank_name, bank_account = self._random_bank()
            tax_rate = round(random.uniform(0.18, 0.32), 4)

            if is_manager:
                manager_ids.append(f"EMP-{i:04d}")

            emp = {
                "employee_id": f"EMP-{i:04d}",
                "full_name": self._unique_name(),
                "department": dept,
                "position": position,
                "hire_date": hire_date.strftime("%Y-%m-%d"),
                "termination_date": termination_date.strftime("%Y-%m-%d") if termination_date else "",
                "employment_status": employment_status,
                "base_salary": base_salary,
                "hourly_rate": hourly_rate,
                "pay_type": pay_type,
                "bank_name": bank_name,
                "bank_account": bank_account,
                "tax_rate": tax_rate,
                "manager_id": random.choice(manager_ids) if manager_ids and not is_manager else "",
            }
            employees.append(emp)

        return pd.DataFrame(employees)

    def generate_payroll(self, employees_df, months=12):
        """Generate bi-weekly payroll records for all active employees."""
        records = []
        record_id = 1
        end_date = datetime(2024, 12, 31)
        start_date = datetime(2024, 1, 1)

        pay_periods = []
        current = start_date
        while current <= end_date:
            period_end = current + timedelta(days=13)
            if period_end > end_date:
                period_end = end_date
            pay_periods.append((current.strftime("%Y-%m-%d"), period_end.strftime("%Y-%m-%d")))
            current = period_end + timedelta(days=1)

        emp_bank_map = {}
        for _, emp in employees_df.iterrows():
            emp_bank_map[emp["employee_id"]] = (emp["bank_name"], emp["bank_account"])

        for emp_idx, emp in employees_df.iterrows():
            eid = emp["employee_id"]
            hire_dt = datetime.strptime(emp["hire_date"], "%Y-%m-%d")
            term_dt = None
            if emp["termination_date"]:
                term_dt = datetime.strptime(emp["termination_date"], "%Y-%m-%d")

            base_salary = emp["base_salary"]
            hourly_rate = emp["hourly_rate"]
            tax_rate = emp["tax_rate"]
            is_sales = emp["department"] == "Sales"
            is_hourly = emp["pay_type"] == "Hourly"

            for ps, pe in pay_periods:
                p_start = datetime.strptime(ps, "%Y-%m-%d")
                p_end = datetime.strptime(pe, "%Y-%m-%d")

                if p_start < hire_dt:
                    continue
                if term_dt and p_start > term_dt + timedelta(days=30):
                    continue

                if is_hourly:
                    hours = round(random.uniform(72, 92), 1)
                    overtime = max(0, round(hours - 80, 1)) if random.random() < 0.3 else 0
                    regular_hours = hours - overtime
                    gross = round(regular_hours * hourly_rate + overtime * hourly_rate * 1.5, 2)
                else:
                    gross = round(base_salary / 2, 2)
                    hours = 80.0
                    overtime = 0.0

                commission = 0.0
                if is_sales and random.random() < 0.6:
                    commission = round(random.uniform(200, 3000), 2)
                    gross += commission

                bonus = 0.0
                if random.random() < 0.05:
                    bonus = round(random.uniform(500, 2000), 2)
                    gross += bonus

                federal_tax = round(gross * tax_rate * 0.6, 2)
                state_tax = round(gross * tax_rate * 0.25, 2)
                social_security = round(min(gross, 10000) * 0.062, 2)
                medicare = round(gross * 0.0145, 2)
                health_ins = round(random.uniform(150, 450), 2)
                retirement = round(gross * random.uniform(0.03, 0.06), 2)
                total_deductions = round(federal_tax + state_tax + social_security + medicare + health_ins + retirement, 2)
                net_pay = round(gross - total_deductions, 2)

                bank_name, bank_account = emp_bank_map.get(eid, self._random_bank())

                records.append({
                    "record_id": f"PR-{record_id:05d}",
                    "employee_id": eid,
                    "pay_period_start": ps,
                    "pay_period_end": pe,
                    "regular_hours": round(hours - overtime, 1) if is_hourly else 80.0,
                    "overtime_hours": overtime,
                    "gross_pay": gross,
                    "net_pay": net_pay,
                    "federal_tax": federal_tax,
                    "state_tax": state_tax,
                    "social_security": social_security,
                    "medicare": medicare,
                    "health_insurance": health_ins,
                    "retirement_401k": retirement,
                    "total_deductions": total_deductions,
                    "commission": commission,
                    "bonus": bonus,
                    "bank_name": bank_name,
                    "bank_account": bank_account,
                    "payment_status": "Paid",
                    "payment_date": (p_end + timedelta(days=3)).strftime("%Y-%m-%d"),
                })
                record_id += 1

        return pd.DataFrame(records)

    def plant_anomalies(self, employees_df, payroll_df):
        """Plant realistic anomalies into the payroll data."""
        anomalies_planted = []
        payroll = payroll_df.copy()
        active_emps = employees_df[employees_df["employment_status"] == "Active"]["employee_id"].tolist()

        # --- 1. Ghost Employees (2) ---
        ghost_ids = [f"EMP-G{str(i).zfill(3)}" for i in range(1, 3)]
        ghost_names = ["Ghost Worker Alpha", "Ghost Worker Beta"]
        ghost_depts = ["Operations", "Marketing"]
        for gid, gname, gdept in zip(ghost_ids, ghost_names, ghost_depts):
            sal = round(random.uniform(4000, 7000), 2)
            for _, row in payroll_df[payroll_df["pay_period_start"] >= "2024-06-01"].head(10).iterrows():
                new_rec = row.copy()
                new_rec["record_id"] = f"PR-GHOST-{gid[-3:]}-{random.randint(1000,9999)}"
                new_rec["employee_id"] = gid
                new_rec["gross_pay"] = round(sal / 2, 2)
                new_rec["net_pay"] = round(new_rec["gross_pay"] * 0.68, 2)
                new_rec["regular_hours"] = 80.0
                new_rec["overtime_hours"] = 0.0
                payroll = pd.concat([payroll, pd.DataFrame([new_rec])], ignore_index=True)
            anomalies_planted.append({
                "type": "Ghost Employee", "employee_id": gid,
                "detail": f"{gname} in {gdept} receiving salary with no HR record"
            })

        # --- 2. Overpayments (4) ---
        overpay_targets = random.sample(active_emps, min(4, len(active_emps)))
        for eid in overpay_targets:
            emp_rows = payroll[(payroll["employee_id"] == eid)].index.tolist()
            if emp_rows:
                idx = random.choice(emp_rows[-3:])
                original = payroll.loc[idx, "gross_pay"]
                multiplier = round(random.uniform(1.8, 2.8), 2)
                new_gross = round(original * multiplier, 2)
                payroll.loc[idx, "gross_pay"] = new_gross
                payroll.loc[idx, "net_pay"] = round(new_gross * 0.68, 2)
                payroll.loc[idx, "overtime_hours"] = round(payroll.loc[idx, "overtime_hours"] + 25, 1)
                anomalies_planted.append({
                    "type": "Overpayment", "employee_id": eid,
                    "detail": f"Gross pay {multiplier}x normal (${original:.2f} -> ${new_gross:.2f})"
                })

        # --- 3. Termination Pay Continuation (2) ---
        terminated = employees_df[employees_df["employment_status"] == "Terminated"].head(2)
        for _, emp in terminated.iterrows():
            eid = emp["employee_id"]
            term_date = emp["termination_date"]
            if term_date:
                term_dt = datetime.strptime(term_date, "%Y-%m-%d")
                cutoff = (term_dt + timedelta(days=45)).strftime("%Y-%m-%d")
                future_mask = (payroll["employee_id"] == eid) & (payroll["pay_period_start"] > cutoff)
                count = future_mask.sum()
                if count > 0:
                    anomalies_planted.append({
                        "type": "Termination Continuation", "employee_id": eid,
                        "detail": f"{count} payments after termination date {term_date}"
                    })

        # --- 4. Bank Account Changes (3) ---
        bank_change_targets = random.sample(active_emps, min(3, len(active_emps)))
        for eid in bank_change_targets:
            emp_rows = payroll[(payroll["employee_id"] == eid)].index.tolist()
            if len(emp_rows) >= 2:
                idx = emp_rows[-1]
                new_bank, new_acct = self._random_bank()
                payroll.loc[idx, "bank_name"] = new_bank
                payroll.loc[idx, "bank_account"] = new_acct
                anomalies_planted.append({
                    "type": "Bank Account Change", "employee_id": eid,
                    "detail": f"Bank changed to {new_bank} acct {new_acct} in last pay period"
                })

        # --- 5. Overtime Spikes (3) ---
        ot_targets = random.sample(active_emps, min(3, len(active_emps)))
        for eid in ot_targets:
            emp_rows = payroll[(payroll["employee_id"] == eid)].index.tolist()
            if emp_rows:
                idx = random.choice(emp_rows[-5:])
                orig_ot = payroll.loc[idx, "overtime_hours"]
                payroll.loc[idx, "overtime_hours"] = round(random.uniform(35, 55), 1)
                rate = payroll_df[payroll_df["employee_id"] == eid].iloc[0]["gross_pay"] / 80 if payroll_df[payroll_df["employee_id"] == eid].iloc[0]["gross_pay"] > 0 else 50
                new_gross = round(80 * (rate * 0.5) + payroll.loc[idx, "overtime_hours"] * (rate * 0.5) * 1.5, 2)
                payroll.loc[idx, "gross_pay"] = new_gross
                payroll.loc[idx, "net_pay"] = round(new_gross * 0.68, 2)
                anomalies_planted.append({
                    "type": "Overtime Spike", "employee_id": eid,
                    "detail": f"Overtime {orig_ot}h -> {payroll.loc[idx, 'overtime_hours']}h ({payroll.loc[idx, 'pay_period_start']})"
                })

        # --- 6. Duplicate Payments (2) ---
        dup_targets = random.sample(active_emps, min(2, len(active_emps)))
        for eid in dup_targets:
            emp_rows = payroll[(payroll["employee_id"] == eid)].head(1)
            if not emp_rows.empty:
                dup = emp_rows.iloc[0].copy()
                dup["record_id"] = f"PR-DUP-{random.randint(1000,9999)}"
                payroll = pd.concat([payroll, pd.DataFrame([dup])], ignore_index=True)
                anomalies_planted.append({
                    "type": "Duplicate Payment", "employee_id": eid,
                    "detail": f"Duplicate of {dup['record_id']} for period {dup['pay_period_start']}"
                })

        # --- 7. Unauthorized Rate Changes (2) ---
        rate_targets = random.sample(active_emps, min(2, len(active_emps)))
        for eid in rate_targets:
            emp_rows = payroll[(payroll["employee_id"] == eid)].index.tolist()
            if len(emp_rows) >= 4:
                midpoint = len(emp_rows) // 2
                for idx in emp_rows[midpoint:]:
                    payroll.loc[idx, "gross_pay"] = round(payroll.loc[idx, "gross_pay"] * 1.35, 2)
                    payroll.loc[idx, "net_pay"] = round(payroll.loc[idx, "gross_pay"] * 0.68, 2)
                anomalies_planted.append({
                    "type": "Rate Change", "employee_id": eid,
                    "detail": f"Gross pay increased ~35% from {payroll.loc[emp_rows[midpoint-1], 'pay_period_start']}"
                })

        # --- 8. Commission Spike (2) ---
        sales_emps = employees_df[employees_df["department"] == "Sales"]["employee_id"].tolist()
        if len(sales_emps) >= 2:
            comm_targets = random.sample(sales_emps, 2)
            for eid in comm_targets:
                emp_rows = payroll[(payroll["employee_id"] == eid)].index.tolist()
                if emp_rows:
                    idx = random.choice(emp_rows[-5:])
                    orig_comm = payroll.loc[idx, "commission"]
                    payroll.loc[idx, "commission"] = round(random.uniform(15000, 25000), 2)
                    payroll.loc[idx, "gross_pay"] += payroll.loc[idx, "commission"] - orig_comm
                    payroll.loc[idx, "net_pay"] = round(payroll.loc[idx, "gross_pay"] * 0.68, 2)
                    anomalies_planted.append({
                        "type": "Commission Spike", "employee_id": eid,
                        "detail": f"Commission ${orig_comm:.2f} -> ${payroll.loc[idx, 'commission']:.2f}"
                    })

        return employees_df, payroll, anomalies_planted

    def generate_full_dataset(self, n_employees=80, months=12):
        """Generate complete dataset with anomalies."""
        self.used_names = set()
        employees_df = self.generate_employees(n_employees)
        payroll_df = self.generate_payroll(employees_df, months)
        employees_df, payroll_df, anomalies = self.plant_anomalies(employees_df, payroll_df)
        return employees_df, payroll_df, anomalies


class AnomalyDetector:
    """Multi-method payroll anomaly detection engine."""

    def __init__(self, employees_df, payroll_df, z_threshold=2.0):
        self.employees = employees_df
        self.payroll = payroll_df
        self.z_threshold = z_threshold
        self.anomalies = []
        self._build_lookups()

    def _build_lookups(self):
        self.emp_map = {}
        for _, row in self.employees.iterrows():
            self.emp_map[row["employee_id"]] = row
        self.payroll_emp_ids = set(self.payroll["employee_id"].unique())
        self.hr_emp_ids = set(self.employees["employee_id"].unique())

    def _get_name(self, eid):
        if eid in self.emp_map:
            return self.emp_map[eid]["full_name"]
        return "Unknown"

    def _get_dept(self, eid):
        if eid in self.emp_map:
            return self.emp_map[eid]["department"]
        return "Unknown"

    def _add_anomaly(self, atype, description, eid, period, amount, risk, evidence, method):
        self.anomalies.append({
            "type": atype,
            "description": description,
            "employee_id": eid,
            "employee_name": self._get_name(eid),
            "department": self._get_dept(eid),
            "pay_period": period,
            "amount": amount,
            "risk_level": risk,
            "evidence": evidence,
            "detection_method": method,
        })

    def detect_ghost_employees(self):
        ghost_ids = self.payroll_emp_ids - self.hr_emp_ids
        for gid in ghost_ids:
            ghost_records = self.payroll[self.payroll["employee_id"] == gid]
            total_paid = ghost_records["gross_pay"].sum()
            periods = ghost_records["pay_period_start"].nunique()
            self._add_anomaly(
                "Ghost Employee",
                f"Employee {gid} has {periods} payroll records but NO HR file",
                gid, f"{periods} periods", total_paid, "CRITICAL",
                f"No matching employee_id in HR system. Total paid: ${total_paid:,.2f}",
                "HR-Payroll Cross-Reference"
            )

    def detect_termination_continuation(self):
        terminated = self.employees[self.employees["employment_status"] == "Terminated"]
        for _, emp in terminated.iterrows():
            eid = emp["employee_id"]
            if emp["termination_date"] and eid in self.payroll_emp_ids:
                term_dt = datetime.strptime(emp["termination_date"], "%Y-%m-%d")
                emp_pay = self.payroll[self.payroll["employee_id"] == eid]
                late_payments = emp_pay[
                    emp_pay["pay_period_start"].apply(lambda x: datetime.strptime(x, "%Y-%m-%d")) > term_dt + timedelta(days=30)
                ]
                if not late_payments.empty:
                    total = late_payments["gross_pay"].sum()
                    count = len(late_payments)
                    periods = ", ".join(late_payments["pay_period_start"].head(3).tolist())
                    self._add_anomaly(
                        "Termination Continuation",
                        f"{count} payments made >30 days after termination ({emp['termination_date']})",
                        eid, periods, total, "HIGH",
                        f"Terminated on {emp['termination_date']}. Payments continued for {count} periods.",
                        "Termination Date Cross-Check"
                    )

    def detect_bank_account_changes(self):
        for eid in self.payroll_emp_ids:
            emp_pay = self.payroll[self.payroll["employee_id"] == eid].sort_values("pay_period_start")
            if len(emp_pay) < 2:
                continue
            accounts = emp_pay["bank_account"].tolist()
            periods = emp_pay["pay_period_start"].tolist()
            for i in range(1, len(accounts)):
                if accounts[i] != accounts[i-1]:
                    self._add_anomaly(
                        "Bank Account Change",
                        f"Direct deposit changed in period {periods[i]}",
                        eid, periods[i], emp_pay.iloc[i]["net_pay"], "MEDIUM",
                        f"Previous: {accounts[i-1]} | New: {accounts[i]}",
                        "Account Change Detection"
                    )
                    break

    def detect_gross_pay_deviation(self):
        for eid in self.payroll_emp_ids:
            emp_pay = self.payroll[self.payroll["employee_id"] == eid]
            if len(emp_pay) < 4:
                continue
            mean_gp = emp_pay["gross_pay"].mean()
            std_gp = emp_pay["gross_pay"].std()
            if std_gp <= 0:
                continue
            outliers = emp_pay[
                (emp_pay["gross_pay"] - mean_gp).abs() / std_gp > self.z_threshold
            ]
            for _, row in outliers.iterrows():
                z = (row["gross_pay"] - mean_gp) / std_gp
                risk = "HIGH" if z > 3 else "MEDIUM"
                self._add_anomaly(
                    "Gross Pay Deviation",
                    f"Pay {z:.1f} standard deviations from personal average",
                    eid, row["pay_period_start"], row["gross_pay"], risk,
                    f"Amount: ${row['gross_pay']:,.2f} | Personal avg: ${mean_gp:,.2f} | Z-score: {z:.2f}",
                    "Z-Score Analysis"
                )

    def detect_overtime_anomalies(self):
        dept_ot = {}
        for eid in self.payroll_emp_ids:
            dept = self._get_dept(eid)
            emp_pay = self.payroll[self.payroll["employee_id"] == eid]
            ot_values = emp_pay["overtime_hours"].values
            if len(ot_values) > 0:
                dept_ot.setdefault(dept, []).extend(ot_values.tolist())

        dept_stats = {}
        for dept, values in dept_ot.items():
            arr = np.array(values)
            dept_stats[dept] = {"mean": arr.mean(), "std": arr.std() if len(arr) > 1 else 1}

        for eid in self.payroll_emp_ids:
            emp_pay = self.payroll[self.payroll["employee_id"] == eid]
            dept = self._get_dept(eid)
            if dept not in dept_stats:
                continue
            stats = dept_stats[dept]
            for _, row in emp_pay.iterrows():
                ot = row["overtime_hours"]
                if ot > 0 and stats["std"] > 0:
                    z = (ot - stats["mean"]) / stats["std"]
                    if z > 2.5:
                        risk = "HIGH" if ot > 30 else "MEDIUM"
                        self._add_anomaly(
                            "Overtime Anomaly",
                            f"Overtime {ot:.1f}h is {z:.1f} std above dept average",
                            eid, row["pay_period_start"], row["gross_pay"], risk,
                            f"OT hours: {ot:.1f} | Dept avg: {stats['mean']:.1f}h | Dept std: {stats['std']:.1f}h",
                            "Department Z-Score"
                        )

    def detect_duplicate_payments(self):
        grouped = self.payroll.groupby(["employee_id", "pay_period_start", "gross_pay"])
        for (eid, period, amount), group in grouped:
            if len(group) > 1:
                total_dup = amount * (len(group) - 1)
                self._add_anomaly(
                    "Duplicate Payment",
                    f"{len(group)-1} duplicate payment(s) of ${amount:,.2f}",
                    eid, period, total_dup, "HIGH",
                    f"Record IDs: {', '.join(group['record_id'].tolist())}",
                    "Exact Match Detection"
                )

    def detect_rate_changes(self):
        for eid in self.payroll_emp_ids:
            emp_pay = self.payroll[self.payroll["employee_id"] == eid].sort_values("pay_period_start")
            if len(emp_pay) < 4:
                continue
            gross_values = emp_pay["gross_pay"].values
            for i in range(3, len(gross_values)):
                before_avg = np.mean(gross_values[:i])
                if before_avg > 0:
                    change_pct = (gross_values[i] - before_avg) / before_avg
                    if abs(change_pct) > 0.25:
                        risk = "HIGH" if change_pct > 0.3 else "MEDIUM"
                        self._add_anomaly(
                            "Unauthorized Rate Change",
                            f"Pay changed {change_pct*100:+.1f}% from historical average",
                            eid, emp_pay.iloc[i]["pay_period_start"], gross_values[i], risk,
                            f"Before avg: ${before_avg:,.2f} | Current: ${gross_values[i]:,.2f} | Change: {change_pct*100:+.1f}%",
                            "Historical Average Comparison"
                        )
                        break

    def detect_commission_anomalies(self):
        for eid in self.payroll_emp_ids:
            emp_pay = self.payroll[self.payroll["employee_id"] == eid]
            comm_records = emp_pay[emp_pay["commission"] > 0]
            if len(comm_records) < 3:
                continue
            mean_comm = comm_records["commission"].mean()
            std_comm = comm_records["commission"].std()
            if std_comm <= 0:
                continue
            spikes = comm_records[
                (comm_records["commission"] - mean_comm).abs() / std_comm > 2.5
            ]
            for _, row in spikes.iterrows():
                z = (row["commission"] - mean_comm) / std_comm
                self._add_anomaly(
                    "Commission Spike",
                    f"Commission ${row['commission']:,.2f} is {z:.1f}x personal average",
                    eid, row["pay_period_start"], row["commission"], "MEDIUM",
                    f"Commission: ${row['commission']:,.2f} | Personal avg: ${mean_comm:,.2f} | Z-score: {z:.2f}",
                    "Commission Z-Score"
                )

    def analyze_benford(self):
        amounts = self.payroll["gross_pay"].values
        first_digits = []
        for a in amounts:
            if a > 0:
                s = str(abs(a))
                for ch in s:
                    if ch.isdigit():
                        first_digits.append(int(ch))
                        break

        if not first_digits:
            return None

        actual_counts = pd.Series(first_digits).value_counts().sort_index()
        total = len(first_digits)
        actual_pct = actual_counts / total * 100

        expected = {}
        for d in range(1, 10):
            expected[d] = round(math.log10(1 + 1/d) * 100, 2)

        expected_series = pd.Series(expected)
        actual_aligned = actual_pct.reindex(range(1, 10), fill_value=0)

        chi_sq = ((actual_aligned - expected_series) ** 2 / expected_series).sum()
        return {
            "actual": actual_aligned.to_dict(),
            "expected": expected,
            "chi_square": round(chi_sq, 4),
            "total_records": total,
            "is_anomaly": chi_sq > 15.0,
        }

    def run_all(self):
        self.anomalies = []
        self.detect_ghost_employees()
        self.detect_termination_continuation()
        self.detect_bank_account_changes()
        self.detect_gross_pay_deviation()
        self.detect_overtime_anomalies()
        self.detect_duplicate_payments()
        self.detect_rate_changes()
        self.detect_commission_anomalies()
        benford = self.analyze_benford()
        return pd.DataFrame(self.anomalies), benford



# ============================================================
# Streamlit Web Interface
# ============================================================

st.set_page_config(
    page_title="Payroll Anomaly Detection System",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Payroll Anomaly Detection System")
st.caption("AI-powered payroll fraud and error detection tool")

# Keep state between Streamlit reruns.
if "employees_df" not in st.session_state:
    st.session_state.employees_df = None
if "payroll_df" not in st.session_state:
    st.session_state.payroll_df = None
if "anomalies_planted" not in st.session_state:
    st.session_state.anomalies_planted = []
if "anomalies_df" not in st.session_state:
    st.session_state.anomalies_df = None
if "benford_data" not in st.session_state:
    st.session_state.benford_data = None

# Sidebar controls
with st.sidebar:
    st.header("Data Management")
    employee_count = st.number_input("Employees", min_value=20, max_value=500, value=80, step=10)
    months = st.number_input("Months", min_value=3, max_value=24, value=12, step=1)
    seed = st.number_input("Random Seed", min_value=1, max_value=9999, value=42, step=1)

    if st.button("Generate Sample Payroll Data", use_container_width=True):
        with st.spinner("Generating payroll data..."):
            generator = PayrollDataGenerator(seed=int(seed))
            employees, payroll, planted = generator.generate_full_dataset(
                int(employee_count), int(months)
            )
            st.session_state.employees_df = employees
            st.session_state.payroll_df = payroll
            st.session_state.anomalies_planted = planted
            st.session_state.anomalies_df = None
            st.session_state.benford_data = None
        st.success("Sample payroll data generated.")

    st.divider()
    uploaded = st.file_uploader("Load Payroll CSV", type=["csv"])
    if uploaded is not None:
        try:
            st.session_state.payroll_df = pd.read_csv(uploaded)
            st.session_state.anomalies_df = None
            st.session_state.benford_data = None
            st.success(f"Loaded {len(st.session_state.payroll_df):,} payroll records.")
        except Exception as exc:
            st.error(f"Failed to load CSV: {exc}")

    st.divider()
    z_threshold = st.slider("Z-Score Threshold", 1.0, 3.5, 2.0, 0.1)

payroll_df = st.session_state.payroll_df
employees_df = st.session_state.employees_df

if payroll_df is None:
    st.info("Use the sidebar to generate sample payroll data or upload a payroll CSV.")
    st.stop()

# Summary cards
total_gross = pd.to_numeric(payroll_df.get("gross_pay", pd.Series(dtype=float)), errors="coerce").sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Employees", f"{len(employees_df):,}" if employees_df is not None else "N/A")
c2.metric("Payroll Records", f"{len(payroll_df):,}")
c3.metric("Total Gross Pay", f"${total_gross:,.0f}")
c4.metric("Anomalies Planted", f"{len(st.session_state.anomalies_planted):,}")

tab_data, tab_detect, tab_analytics, tab_benford = st.tabs(
    ["📊 Data Management", "🚨 Anomaly Detection", "📈 Analytics", "🔢 Benford's Law"]
)

with tab_data:
    st.subheader("Payroll Data")
    if employees_df is not None:
        st.write("Employees")
        st.dataframe(employees_df, use_container_width=True, height=300)
    st.write("Payroll Records")
    st.dataframe(payroll_df, use_container_width=True, height=400)

    if st.session_state.anomalies_planted:
        st.subheader("Planted Anomalies (Ground Truth)")
        st.dataframe(pd.DataFrame(st.session_state.anomalies_planted), use_container_width=True)

    st.download_button(
        "Download Payroll CSV",
        payroll_df.to_csv(index=False).encode("utf-8"),
        file_name="payroll_data.csv",
        mime="text/csv",
    )

with tab_detect:
    st.subheader("Run Full Anomaly Detection")

    if st.button("🚨 Run Full Detection", type="primary", use_container_width=True):
        with st.spinner("Running anomaly detection..."):
            try:
                emp_df = employees_df if employees_df is not None else pd.DataFrame()
                detector = AnomalyDetector(emp_df, payroll_df, z_threshold=float(z_threshold))
                anomalies, benford = detector.run_all()
                st.session_state.anomalies_df = anomalies
                st.session_state.benford_data = benford
            except Exception as exc:
                st.error(f"Detection failed: {exc}")

    anomalies_df = st.session_state.anomalies_df

    if anomalies_df is not None:
        total = len(anomalies_df)
        critical = int((anomalies_df["risk_level"] == "CRITICAL").sum()) if total else 0
        high = int((anomalies_df["risk_level"] == "HIGH").sum()) if total else 0
        impact = pd.to_numeric(anomalies_df["amount"], errors="coerce").fillna(0).sum() if total else 0

        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Anomalies Found", f"{total:,}")
        d2.metric("Critical Alerts", f"{critical:,}")
        d3.metric("High Risk", f"{high:,}")
        d4.metric("Estimated Financial Impact", f"${impact:,.0f}")

        st.subheader("Detection Results")
        if anomalies_df.empty:
            st.success("No anomalies detected.")
        else:
            display_cols = [
                "type", "risk_level", "employee_id", "employee_name",
                "department", "pay_period", "amount", "evidence"
            ]
            st.dataframe(
                anomalies_df[[c for c in display_cols if c in anomalies_df.columns]],
                use_container_width=True,
                height=500,
            )
            st.download_button(
                "Download Anomaly Report",
                anomalies_df.to_csv(index=False).encode("utf-8"),
                file_name="anomalies_report.csv",
                mime="text/csv",
            )
    else:
        st.info("Click 'Run Full Detection' to analyze the payroll data.")

with tab_analytics:
    anomalies_df = st.session_state.anomalies_df

    if anomalies_df is None:
        st.info("Run anomaly detection first to view analytics.")
    elif anomalies_df.empty:
        st.success("No anomalies detected.")
    else:
        st.subheader("Anomaly Analytics")

        type_counts = anomalies_df["type"].value_counts()
        st.bar_chart(type_counts)

        risk_counts = anomalies_df["risk_level"].value_counts()
        st.write("Risk Level Distribution")
        st.bar_chart(risk_counts)

        amounts = pd.to_numeric(payroll_df["gross_pay"], errors="coerce").dropna()
        st.write("Gross Pay Distribution")
        hist_df = pd.DataFrame({"Gross Pay": amounts})
        st.line_chart(hist_df["Gross Pay"].reset_index(drop=True))

        if "pay_period" in anomalies_df.columns:
            months_series = anomalies_df["pay_period"].astype(str).str[:7]
            monthly = months_series.value_counts().sort_index()
            st.write("Monthly Anomaly Trend")
            st.line_chart(monthly)

with tab_benford:
    benford = st.session_state.benford_data

    if benford is None:
        st.info("Run anomaly detection first to view Benford's Law analysis.")
    else:
        st.subheader("Benford's Law Analysis")
        st.write(
            "Benford's Law states that naturally occurring datasets tend to have "
            "smaller leading digits more frequently. A strong deviation can be a "
            "screening indicator for fabricated or manipulated values."
        )

        b1, b2, b3 = st.columns(3)
        b1.metric("Chi-Square Statistic", f"{benford['chi_square']:.4f}")
        b2.metric("Records Analyzed", f"{benford['total_records']:,}")
        b3.metric(
            "Status",
            "ANOMALY DETECTED" if benford["is_anomaly"] else "WITHIN NORMAL RANGE",
        )

        digits = list(range(1, 10))
        comparison = pd.DataFrame(
            {
                "Actual %": [benford["actual"].get(d, 0) for d in digits],
                "Expected %": [benford["expected"][d] for d in digits],
            },
            index=digits,
        )
        comparison.index.name = "Leading Digit"
        st.bar_chart(comparison)
        st.dataframe(comparison, use_container_width=True)

st.caption("Payroll Anomaly Detection System v1.0")
