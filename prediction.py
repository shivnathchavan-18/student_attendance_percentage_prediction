
def calculate_attendance(total, attended):

    if total <= 0:
        return 0

    return round((attended / total) * 100, 2)


def attendance_status(percentage):

    if percentage >= 75:
        return "Safe"

    return "Shortage"
