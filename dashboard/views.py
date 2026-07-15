from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.shortcuts import render
from django.utils import timezone

from billing.models import Bill, BillItem


@login_required
def dashboard_view(request):
    today = timezone.localdate()

    todays_bills = Bill.objects.filter(created_at__date=today)

    todays_sales = todays_bills.aggregate(total=Sum("grand_total"))["total"] or 0
    number_of_bills = todays_bills.count()
    total_orders = number_of_bills
    pending_orders = todays_bills.filter(payment_status="PENDING").count()
    todays_revenue = todays_bills.filter(payment_status="PAID").aggregate(
        total=Sum("grand_total")
    )["total"] or 0

    average_bill_value = (todays_sales / number_of_bills) if number_of_bills else 0

    # "Total Customers" approximated as distinct tables served + takeaway orders today,
    # since the POS doesn't currently capture a guest count per bill.
    dine_in_tables_today = (
        todays_bills.filter(takeaway=False, table__isnull=False)
        .values("table")
        .distinct()
        .count()
    )
    takeaway_orders_today = todays_bills.filter(takeaway=True).count()
    total_customers = dine_in_tables_today + takeaway_orders_today

    top_items = (
        BillItem.objects.filter(bill__created_at__date=today)
        .values("item__name")
        .annotate(total_qty=Sum("quantity"))
        .order_by("-total_qty")[:5]
    )

    payment_totals = todays_bills.aggregate(
        cash=Sum("cash_amount"),
        upi=Sum("upi_amount"),
        card=Sum("card_amount"),
    )
    payment_labels = ["Cash", "UPI", "Card"]
    payment_values = [
        float(payment_totals["cash"] or 0),
        float(payment_totals["upi"] or 0),
        float(payment_totals["card"] or 0),
    ]

    recent_bills = Bill.objects.all()[:10]

    context = {
        "todays_sales": todays_sales,
        "number_of_bills": number_of_bills,
        "total_customers": total_customers,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "todays_revenue": todays_revenue,
        "average_bill_value": average_bill_value,
        "top_items": top_items,
        "payment_labels": payment_labels,
        "payment_values": payment_values,
        "recent_bills": recent_bills,
    }

    return render(request, "dashboard.html", context)