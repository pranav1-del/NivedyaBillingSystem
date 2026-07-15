from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from django.views.decorators.http import require_POST

from billing.models import Bill
from .utils import print_bill_receipt, ThermalPrinterError


@login_required
@require_POST
def print_bill(request, bill_id):
    bill = get_object_or_404(Bill, bill_number=bill_id)

    try:
        print_bill_receipt(bill)
        bill.printed = True
        bill.save(update_fields=["printed"])
        messages.success(request, f"Bill #{bill.bill_number} sent to thermal printer.")
    except ThermalPrinterError as exc:
        messages.error(request, f"Printing failed: {exc}")

    return redirect("bill_detail", bill.bill_number)