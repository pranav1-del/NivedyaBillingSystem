from django.conf import settings


class ThermalPrinterError(Exception):
    """Raised when the thermal printer can't be reached or fails to print."""


def _get_printer():
    """
    Returns a connected python-escpos Printer instance based on
    settings.THERMAL_PRINTER. Raises ThermalPrinterError with a clear
    message if the library isn't installed or the printer isn't reachable.
    """
    try:
        from escpos.printer import Network, Usb, File
    except ImportError as exc:
        raise ThermalPrinterError(
            "python-escpos isn't installed. Run: pip install python-escpos"
        ) from exc

    config = settings.THERMAL_PRINTER
    connection = config.get("CONNECTION", "network")

    try:
        if connection == "network":
            return Network(config["NETWORK_IP"])
        elif connection == "usb":
            return Usb(config["USB_VENDOR_ID"], config["USB_PRODUCT_ID"])
        elif connection == "file":
            return File(config["FILE_PATH"])
        else:
            raise ThermalPrinterError(
                f"Unknown THERMAL_PRINTER CONNECTION type: '{connection}'. "
                "Use 'network', 'usb', or 'file'."
            )
    except ThermalPrinterError:
        raise
    except Exception as exc:
        raise ThermalPrinterError(f"Could not connect to thermal printer: {exc}") from exc


def print_bill_receipt(bill):
    """
    Sends a formatted receipt for the given billing.models.Bill instance
    to the configured ESC/POS thermal printer and cuts the paper.
    """
    printer = _get_printer()

    try:
        printer.set(align="center", bold=True, width=2, height=2)
        printer.text(f"{settings.RESTAURANT_NAME}\n")

        printer.set(align="center", bold=False, width=1, height=1)
        if bill.takeaway:
            printer.text("Take Away\n")
        elif bill.table:
            printer.text(f"Table {bill.table.table_number}\n")

        printer.text("--------------------------------\n")
        printer.set(align="left")
        printer.text(f"Bill No: {bill.bill_number}\n")
        printer.text(f"Date: {bill.created_at.strftime('%d %b %Y, %H:%M')}\n")
        printer.text("--------------------------------\n")

        for bill_item in bill.items.all():
            name = bill_item.item.name if bill_item.item else "Deleted Item"
            line = f"{name[:18]:<18} x{bill_item.quantity:<3} {bill_item.total:>7}\n"
            printer.text(line)

        printer.text("--------------------------------\n")
        printer.text(f"{'Subtotal':<20}{bill.subtotal:>12}\n")
        printer.text(f"{'GST':<20}{bill.gst:>12}\n")
        printer.text(f"{'Discount':<20}{bill.discount:>12}\n")

        printer.set(bold=True)
        printer.text(f"{'Grand Total':<20}{bill.grand_total:>12}\n")
        printer.set(bold=False)

        printer.text("--------------------------------\n")
        printer.text(f"Cash: {bill.cash_amount}   UPI: {bill.upi_amount}   Card: {bill.card_amount}\n")
        printer.text(f"Paid: {bill.total_paid}   Balance: {bill.balance}   Change: {bill.change}\n")
        printer.text("--------------------------------\n")

        printer.set(align="center")
        printer.text("Thank you, visit again!\n\n")

        printer.cut()

    finally:
        try:
            printer.close()
        except Exception:
            pass