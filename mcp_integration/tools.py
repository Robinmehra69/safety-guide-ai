
# Fictional enterprise employee database

MOCK_USERS = {
    "EMP001": {
        "name": "Rahul Sharma",
        "roles": ["employee", "vendor_creator"]
    },
    "EMP002": {
        "name": "Priya Verma",
        "roles": ["employee", "vendor_approver"]
    },
    "EMP003": {
        "name": "Amit Kumar",
        "roles": [
            "employee",
            "vendor_creator",
            "vendor_approver"
        ]
    },
}


# Fictional Segregation of Duties rules

SOD_CONFLICTS = [
    {
        "role_1": "vendor_creator",
        "role_2": "vendor_approver",
        "reason": (
            "A user should not create and approve "
            "the same vendor payment."
        )
    }
]


# Tool 1: Get roles assigned to an employee

def get_user_roles(employee_id: str):

    user = MOCK_USERS.get(employee_id)

    if not user:
        return {
            "found": False,
            "message": "Employee not found."
        }

    return {
        "found": True,
        "employee_id": employee_id,
        "name": user["name"],
        "roles": user["roles"]
    }


# Tool 2: Check Segregation of Duties conflicts

def check_sod_conflicts(employee_id: str):

    user = MOCK_USERS.get(employee_id)

    if not user:
        return {
            "found": False,
            "message": "Employee not found."
        }

    assigned_roles = user["roles"]
    conflicts_found = []

    for rule in SOD_CONFLICTS:

        role_1 = rule["role_1"]
        role_2 = rule["role_2"]

        if role_1 in assigned_roles and role_2 in assigned_roles:

            conflicts_found.append({
                "conflicting_roles": [role_1, role_2],
                "reason": rule["reason"]
            })

    return {
        "found": True,
        "employee_id": employee_id,
        "conflict_detected": len(conflicts_found) > 0,
        "conflicts": conflicts_found
    }
