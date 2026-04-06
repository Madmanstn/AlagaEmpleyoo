import json
from django.conf import settings


def get_ai_client():
    import anthropic
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def assign_employees_to_project(project):
    """
    AI analyzes employees and recommends
    best fits for a project.
    Returns list of recommendations.
    """
    from apps.employees.models import EmployeeProfile

    # Gather candidate data
    candidates = []
    profiles = EmployeeProfile.objects.filter(
        is_available=True,
        employment_status='active'
    ).select_related('user')

    for profile in profiles:
        candidates.append({
            'id': profile.user.id,
            'name': profile.user.get_full_name(),
            'trade': profile.get_trade_display(),
            'skills': [s.name for s in profile.skills.all()],
            'kpi_score': profile.get_performance_score(),
            'attendance_rate': profile.get_attendance_rate(),
            'workload_hours': profile.current_workload_hours,
            'experience_years': profile.years_of_experience,
        })

    if not candidates:
        return []

    # Build prompt
    project_data = {
        'name': project.name,
        'phase': project.get_phase_display(),
        'required_skills': [
            s.name for s in project.required_skills.all()
        ],
        'priority': project.get_priority_display(),
        'deadline': str(project.deadline) if project.deadline else 'Not set',
    }

    prompt = f"""
You are an HR AI assistant for a construction company called AlagaEmpleyo.

Analyze the following project and candidate workers,
then recommend the TOP 3 best-fit employees.

PROJECT:
{json.dumps(project_data, indent=2)}

CANDIDATES:
{json.dumps(candidates, indent=2)}

SCORING WEIGHTS:
- Skill match: 40%
- KPI/Performance score: 30%
- Attendance rate: 20%
- Low workload (available): 10%

Return ONLY a valid JSON array like this:
[
  {{
    "employee_id": 1,
    "match_score": 87.5,
    "rationale": "Strong mason skills with 92% attendance..."
  }},
  {{
    "employee_id": 2,
    "match_score": 82.0,
    "rationale": "Experienced welder with low workload..."
  }}
]

Return ONLY the JSON array. No other text.
"""

    try:
        client = get_ai_client()
        response = client.messages.create(
            model='claude-sonnet-4-20250514',
            max_tokens=1000,
            messages=[{'role': 'user', 'content': prompt}]
        )
        result = response.content[0].text.strip()
        recommendations = json.loads(result)
        return recommendations
    except Exception as e:
        print(f"AI Assignment Error: {e}")
        return []


def analyze_employee_performance(employee):
    """
    AI analyzes an employee's attendance
    and performance history.
    Returns insight text.
    """
    from apps.attendance.models import AttendanceRecord
    from apps.performance.models import SupervisorRating, KPI
    from datetime import date

    # Gather data
    total_attendance = AttendanceRecord.objects.filter(
        employee=employee
    ).count()
    present_count = AttendanceRecord.objects.filter(
        employee=employee, status='present'
    ).count()
    late_count = AttendanceRecord.objects.filter(
        employee=employee, status='late'
    ).count()
    absent_count = AttendanceRecord.objects.filter(
        employee=employee, status='absent'
    ).count()

    ratings = SupervisorRating.objects.filter(
        employee=employee
    ).order_by('-created_at')[:5]
    kpis = KPI.objects.filter(
        employee=employee
    ).order_by('-created_at')[:5]

    ratings_data = [
        {
            'period': r.period,
            'overall': r.overall_score,
            'efficiency': r.efficiency,
            'quality': r.quality,
            'safety': r.safety_compliance,
        }
        for r in ratings
    ]

    kpi_data = [
        {
            'period': k.period,
            'score': k.kpi_score,
            'completed': k.tasks_completed,
            'total': k.tasks_total,
        }
        for k in kpis
    ]

    try:
        profile = employee.profile
        trade = profile.get_trade_display()
        experience = profile.years_of_experience
    except Exception:
        trade = 'Unknown'
        experience = 0

    prompt = f"""
You are an HR performance analyst for AlagaEmpleyo,
a construction HR management system.

Analyze this worker's data and provide:
1. A brief performance summary (2-3 sentences)
2. Any risk flags (attendance issues, performance drops)
3. One actionable HR recommendation

WORKER: {employee.get_full_name()}
TRADE: {trade}
EXPERIENCE: {experience} years

ATTENDANCE:
- Total Records: {total_attendance}
- Present: {present_count}
- Late: {late_count}
- Absent: {absent_count}
- Attendance Rate: {round((present_count/max(total_attendance,1))*100, 1)}%

RECENT KPI RECORDS:
{json.dumps(kpi_data, indent=2)}

RECENT SUPERVISOR RATINGS:
{json.dumps(ratings_data, indent=2)}

Be constructive, fair, and professional.
Keep response under 150 words.
"""

    try:
        client = get_ai_client()
        response = client.messages.create(
            model='claude-sonnet-4-20250514',
            max_tokens=500,
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response.content[0].text.strip()
    except Exception as e:
        return f"AI analysis unavailable: {str(e)}"


def check_workload_balance():
    """
    AI checks all workers for overload
    and underutilization.
    """
    from apps.employees.models import EmployeeProfile

    profiles = EmployeeProfile.objects.filter(
        employment_status='active'
    ).select_related('user')

    workers_data = [
        {
            'id': p.user.id,
            'name': p.user.get_full_name(),
            'trade': p.get_trade_display(),
            'workload_hours': p.current_workload_hours,
            'is_available': p.is_available,
        }
        for p in profiles
    ]

    prompt = f"""
You are a workload analyst for AlagaEmpleyo construction HR system.

Review these workers and identify:
1. Overloaded workers (40+ hours)
2. Underutilized workers (0 hours, available)
3. One recommendation to balance workload

WORKERS:
{json.dumps(workers_data, indent=2)}

Return ONLY valid JSON:
{{
  "overloaded": [
    {{"employee_id": 1, "reason": "..."}}
  ],
  "underutilized": [
    {{"employee_id": 2, "reason": "..."}}
  ],
  "recommendation": "..."
}}
"""

    try:
        client = get_ai_client()
        response = client.messages.create(
            model='claude-sonnet-4-20250514',
            max_tokens=800,
            messages=[{'role': 'user', 'content': prompt}]
        )
        result = response.content[0].text.strip()
        return json.loads(result)
    except Exception as e:
        print(f"Workload Check Error: {e}")
        return {}