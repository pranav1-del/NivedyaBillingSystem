import calendar
from datetime import date

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone

from accounts.decorators import role_required
from billing.models import Bill


@role_required("Admin", "Manager")
def reports_dashboard(request):
    today = timezone.localdate()
    day_name = today.strftime("%A")
    month_name = today.strftime("%B")

    todays_bills = Bill.objects.filter(created_at__date=today)
    todays_sale = todays_bills.aggregate(total=Sum("grand_total"))["total"] or 0

    month_bills = Bill.objects.filter(
        created_at__year=today.year,
        created_at__month=today.month,
    )
    total_revenue_month = month_bills.aggregate(total=Sum("grand_total"))["total"] or 0

    today_payment = todays_bills.aggregate(
        cash=Sum("cash_amount"),
        upi=Sum("upi_amount"),
        card=Sum("card_amount"),
    )
    today_payment_labels = ["Cash", "UPI", "Card"]
    today_payment_values = [
        float(today_payment["cash"] or 0),
        float(today_payment["upi"] or 0),
        float(today_payment["card"] or 0),
    ]

    month_payment = month_bills.aggregate(
        cash=Sum("cash_amount"),
        upi=Sum("upi_amount"),
        card=Sum("card_amount"),
    )
    month_payment_labels = ["Cash", "UPI", "Card"]
    month_payment_values = [
        float(month_payment["cash"] or 0),
        float(month_payment["upi"] or 0),
        float(month_payment["card"] or 0),
    ]

    days_in_month = calendar.monthrange(today.year, today.month)[1]

    daily_totals = (
        month_bills
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(total=Sum("grand_total"))
        .order_by("day")
    )
    daily_map = {entry["day"]: float(entry["total"] or 0) for entry in daily_totals}

    line_labels = []
    line_values = []
    for day_num in range(1, days_in_month + 1):
        current_day = date(today.year, today.month, day_num)
        line_labels.append(current_day.strftime("%d %b"))
        line_values.append(daily_map.get(current_day, 0))

    context = {
        "today": today,
        "day_name": day_name,
        "month_name": month_name,
        "todays_sale": todays_sale,
        "total_revenue_month": total_revenue_month,
        "today_payment_labels": today_payment_labels,
        "today_payment_values": today_payment_values,
        "month_payment_labels": month_payment_labels,
        "month_payment_values": month_payment_values,
        "line_labels": line_labels,
        "line_values": line_values,
    }

    return render(request, "reports/reports.html", context)