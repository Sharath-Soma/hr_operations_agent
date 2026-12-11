from datetime import date
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("HR Operations Server")

# Demonstration data only. Replace with an authorized HR database in production.
employees = {
    "E001": {
        "name": "Rahul Sharma",
        "department": "Engineering",
        "designation": "Software Engineer",
        "email": "rahul@example.com",
        "leave_balance": {"casual": 8, "sick": 6, "earned": 12},
    },
    "E002": {
        "name": "Priya Reddy",
        "department": "Human Resources",
        "designation": "HR Executive",
        "email": "priya@example.com",
        "leave_balance": {"casual": 7, "sick": 6, "earned": 10},
    },
    "E003": {
        "name": "Arjun Kumar",
        "department": "Finance",
        "designation": "Accountant",
        "email": "arjun@example.com",
        "leave_balance": {"casual": 5, "sick": 4, "earned": 9},
    },
}

leave_applications = []
next_application_number = 1


@mcp.tool()
def get_employee_details(employee_id: str):
    """Retrieve an employee's name, department, designation, and email using their employee ID."""
    employee_id = employee_id.strip().upper()
    employee = employees.get(employee_id)
    if not employee:
        return f"Employee {employee_id} was not found. Please check the employee ID."

    return (
        f"Employee ID: {employee_id}\n"
        f"Name: {employee['name']}\n"
        f"Department: {employee['department']}\n"
        f"Designation: {employee['designation']}\n"
        f"Email: {employee['email']}"
    )


@mcp.tool()
def get_leave_balance(employee_id: str):
    """Check an employee's available casual, sick, and earned leave balances."""
    employee_id = employee_id.strip().upper()
    employee = employees.get(employee_id)
    if not employee:
        return f"Employee {employee_id} was not found."

    balances = employee["leave_balance"]
    return (
        f"Leave balance for {employee['name']} ({employee_id}):\n"
        f"Casual leave: {balances['casual']} days\n"
        f"Sick leave: {balances['sick']} days\n"
        f"Earned leave: {balances['earned']} days\n"
        "Balances are demonstration values. Pending applications do not deduct leave."
    )


@mcp.tool()
def get_leave_policy():
    """Retrieve the sample organization's leave policy for casual, sick, and earned leave."""
    return (
        "Sample HR Leave Policy:\n"
        "1. Casual Leave: 8 days per year for eligible employees.\n"
        "2. Sick Leave: 6 days per year. Supporting documentation may be requested.\n"
        "3. Earned Leave: 12 days per year, subject to manager approval.\n"
        "4. Employees should submit leave requests in advance whenever possible.\n"
        "5. Submitting a request does not mean it is approved. The manager/HR team must review it.\n"
        "This is sample policy text for the prototype, not a real company's official policy."
    )


@mcp.tool()
def apply_for_leave(employee_id: str, leave_type: str, start_date: str, end_date: str, reason: str):
    """Submit a leave request. Dates must use YYYY-MM-DD. The request is created as Pending, not approved."""
    global next_application_number

    employee_id = employee_id.strip().upper()
    leave_type = leave_type.strip().lower()
    reason = reason.strip()

    employee = employees.get(employee_id)
    if not employee:
        return f"Employee {employee_id} was not found. No request was submitted."
    if leave_type not in ("casual", "sick", "earned"):
        return "Invalid leave type. Choose casual, sick, or earned."
    if not reason:
        return "Please provide a reason for the leave request."

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError:
        return "Invalid date. Please use YYYY-MM-DD format."

    if end < start:
        return "End date cannot be earlier than start date."
    if start < date.today():
        return "A leave request cannot start in the past."

    days_requested = (end - start).days + 1
    available = employee["leave_balance"][leave_type]
    if days_requested > available:
        return (
            f"Request not submitted. You requested {days_requested} {leave_type} leave days, "
            f"but your displayed balance is {available} days."
        )

    application_id = f"HR{next_application_number:03d}"
    next_application_number += 1
    leave_applications.append({
        "application_id": application_id,
        "employee_id": employee_id,
        "leave_type": leave_type,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days": days_requested,
        "reason": reason,
        "status": "Pending",
    })

    return (
        f"Leave request submitted successfully.\n"
        f"Application ID: {application_id}\n"
        f"Employee: {employee['name']} ({employee_id})\n"
        f"Leave type: {leave_type.title()}\n"
        f"Dates: {start.isoformat()} to {end.isoformat()} ({days_requested} days)\n"
        "Status: Pending\n"
        "This request has NOT been approved. Please wait for manager/HR review."
    )


@mcp.tool()
def check_leave_status(employee_id: str, application_id: str):
    """Check the status of a leave request using the employee ID and application ID."""
    employee_id = employee_id.strip().upper()
    application_id = application_id.strip().upper()

    for application in leave_applications:
        if (application["employee_id"] == employee_id and
                application["application_id"] == application_id):
            return (
                f"Application ID: {application['application_id']}\n"
                f"Employee: {employee_id}\n"
                f"Leave type: {application['leave_type'].title()}\n"
                f"Dates: {application['start_date']} to {application['end_date']}\n"
                f"Days: {application['days']}\n"
                f"Reason: {application['reason']}\n"
                f"Status: {application['status']}"
            )

    return "No matching leave application was found. Check the employee ID and application ID."


if __name__ == "__main__":
    mcp.run(transport="stdio")