# agents/assignment.py

from typing import List, Dict

class AssignmentEngine:
    def __init__(self):
        pass

    def assign_tasks(self, pending_tasks: List[Dict], team_data: List[Dict]) -> List[Dict]:
        """
        Assign pending tasks to team members based on role matching and availability.
        """
        if not pending_tasks or not team_data:
            return pending_tasks

        # Sort team members by availability (descending) to distribute tasks fairly
        team_data.sort(key=lambda x: x['availability'], reverse=True)

        # Create a copy of team data to track current availability
        current_team = [member.copy() for member in team_data]

        for task in pending_tasks:
            # Try to find a suitable team member based on role and availability
            # For simplicity, we'll assume task titles or descriptions contain role keywords
            # or just assign to the most available person if no role match is found.
            
            assigned_member = None
            
            # 1. Try to match role (e.g., developer, devops, ai engineer)
            # This is a simple heuristic; in a real scenario, you'd use LLM or more complex rules.
            for member in current_team:
                if member['availability'] > 0:
                    # Simple role matching: check if role name is in task title/description
                    if member['role'].lower() in task['title'].lower() or member['role'].lower() in task['description'].lower():
                        assigned_member = member
                        break
            
            # 2. If no role match, assign to the person with the most availability
            if not assigned_member:
                for member in current_team:
                    if member['availability'] > 0:
                        assigned_member = member
                        break
            
            # 3. If a member was found, assign the task and decrement availability
            if assigned_member:
                task['assigned_to'] = assigned_member['name']
                assigned_member['availability'] -= 1
            else:
                task['assigned_to'] = "Unassigned (No availability)"

        return pending_tasks
