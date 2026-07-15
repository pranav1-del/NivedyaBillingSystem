from decimal import Decimal, ROUND_HALF_UP

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from menu.models import MenuItem, Category
from tables.models import RestaurantTable
from settings_app.models import RestaurantSettings
from .models import CartItem, Bill, BillItem


@login_required
def pos(request):
    table_id = request.session.get("table_id")
    takeaway = request.session.get("takeaway", False)

    selected_table = None
    if table_id:
        selected_table = get_object_or_404(RestaurantTable, id=table_id)

    occupied_tables = RestaurantTable.objects.filter(
        cartitem__isnull=False
    ).distinct()

    if takeaway:
        cart = CartItem.objects.filter(table=None)
    else:
        cart = CartItem.objects.filter(table=selected_table)

    category_id = request.GET.get("category")
    search = request.GET.get("search")

    items = MenuItem.objects.filter(available=True)

    if category_id:
        items = items.filter(category_id=category_id)

    if search:
        items = items.filter(name__icontains=search)

    subtotal = sum(item.total() for item in cart)

    restaurant_settings = RestaurantSettings.load()
    gst_percent = restaurant_settings.gst_percent or Decimal("0")
    gst = (subtotal * gst_percent / Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    grand_total = subtotal + gst

    context = {
        "tables": RestaurantTable.objects.all().order_by("table_number"),
        "occupied_tables": occupied_tables,
        "selected_table": selected_table,
        "takeaway": takeaway,
        "categories": Category.objects.all().order_by("name"),
        "items": items,
        "selected_category": category_id,
        "search": search,
        "cart": cart,
        "subtotal": subtotal,
        "gst": gst,
        "gst_percent": gst_percent,
        "grand_total": grand_total,
    }

    return render(request, "billing/pos.html", context)


@login_required
def select_table(request, table_id):
    request.session["table_id"] = table_id
    request.session["takeaway"] = False
    request.session.modified = True
    return redirect("pos")


@login_required
def select_takeaway(request):
    request.session["table_id"] = None
    request.session["takeaway"] = True
    request.session.modified = True
    return redirect("pos")


@login_required
def add_to_cart(request, item_id):
    table_id = request.session.get("table_id")
    takeaway = request.session.get("takeaway", False)

    if not table_id and not takeaway:
        return redirect("pos")

    table = get_object_or_404(RestaurantTable, id=table_id) if table_id else None
    item = get_object_or_404(MenuItem, id=item_id)

    cart_item, created = CartItem.objects.get_or_create(
        table=table,
        item=item,
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect("pos")


@login_required
def increase_quantity(request, cart_id):
    cart_item = get_object_or_404(CartItem, id=cart_id)
    cart_item.quantity += 1
    cart_item.save()
    return redirect("pos")


@login_required
def decrease_quantity(request, cart_id):
    cart_item = get_object_or_404(CartItem, id=cart_id)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    return redirect("pos")


@login_required
def remove_item(request, cart_id):
    cart_item = get_object_or_404(CartItem, id=cart_id)
    cart_item.delete()
    return redirect("pos")


@login_required
@require_POST
def generate_bill(request):
    table_id = request.session.get("table_id")
    takeaway = request.session.get("takeaway", False)

    table = None
    if table_id:
        table = get_object_or_404(RestaurantTable, id=table_id)

    if takeaway:
        cart = CartItem.objects.filter(table=None)
    else:
        cart = CartItem.objects.filter(table=table)

    if not cart.exists():
        return redirect("pos")

    cash = Decimal(request.POST.get("cash_amount") or 0)
    upi = Decimal(request.POST.get("upi_amount") or 0)
    card = Decimal(request.POST.get("card_amount") or 0)

    subtotal = sum(item.total() for item in cart)

    restaurant_settings = RestaurantSettings.load()
    gst_percent = restaurant_settings.gst_percent or Decimal("0")
    gst = (subtotal * gst_percent / Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    discount = Decimal("0")
    grand_total = subtotal + gst - discount

    total_paid = cash + upi + card
    balance = max(grand_total - total_paid, Decimal("0"))
    change = max(total_paid - grand_total, Decimal("0"))

    status = "PAID"
    if balance > 0:
        status = "PENDING"

    bill = Bill.objects.create(
        table=table,
        takeaway=takeaway,
        created_by=request.user,
        subtotal=subtotal,
        gst=gst,
        discount=discount,
        grand_total=grand_total,
        cash_amount=cash,
        upi_amount=upi,
        card_amount=card,
        total_paid=total_paid,
        balance=balance,
        change=change,
        payment_status=status,
    )

    for cart_item in cart:
        BillItem.objects.create(
            bill=bill,
            item=cart_item.item,
            quantity=cart_item.quantity,
            price=cart_item.item.price,
            total=cart_item.total(),
        )

    cart.delete()

    request.session["table_id"] = None
    request.session["takeaway"] = False

    return redirect("bill_detail", bill.bill_number)


@login_required
def bill_detail(request, bill_id):
    bill = get_object_or_404(Bill, bill_number=bill_id)
    return render(
        request,
        "billing/bill_detail.html",
        {"bill": bill},
    )


@login_required
def pending_bills(request):
    bills = Bill.objects.filter(payment_status="PENDING").order_by("-created_at")
    return render(request, "billing/pending_bills.html", {"bills": bills})


@login_required
@require_POST
def settle_bill(request, bill_id):
    """
    Adds additional cash/UPI/card payment to a PENDING bill and marks it
    PAID once the outstanding balance reaches zero.
    """
    bill = get_object_or_404(Bill, bill_number=bill_id)

    if bill.payment_status != "PENDING":
        messages.info(request, f"Bill #{bill.bill_number} is already paid.")
        return redirect("bill_detail", bill.bill_number)

    extra_cash = Decimal(request.POST.get("cash_amount") or 0)
    extra_upi = Decimal(request.POST.get("upi_amount") or 0)
    extra_card = Decimal(request.POST.get("card_amount") or 0)

    if extra_cash < 0 or extra_upi < 0 or extra_card < 0:
        messages.error(request, "Payment amounts can't be negative.")
        return redirect("bill_detail", bill.bill_number)

    bill.cash_amount += extra_cash
    bill.upi_amount += extra_upi
    bill.card_amount += extra_card
    bill.total_paid = bill.cash_amount + bill.upi_amount + bill.card_amount

    bill.balance = max(bill.grand_total - bill.total_paid, Decimal("0"))
    bill.change = max(bill.total_paid - bill.grand_total, Decimal("0"))

    if bill.balance <= 0:
        bill.payment_status = "PAID"
        messages.success(request, f"Bill #{bill.bill_number} is now fully paid.")
    else:
        messages.success(
            request,
            f"Payment recorded. Remaining balance: ₹{bill.balance}",
        )

    bill.save()

    return redirect("bill_detail", bill.bill_number)


@login_required
def bill_print(request, bill_id):
    """
    Print-friendly on-screen receipt (browser print / preview).
    To send directly to the ESC/POS thermal printer instead, see
    printer.views.print_bill, which this template's "Print to Thermal
    Printer" button posts to.
    """
    bill = get_object_or_404(Bill, bill_number=bill_id)
    return render(
        request,
        "billing/bill_print.html",
        {"bill": bill},
    )