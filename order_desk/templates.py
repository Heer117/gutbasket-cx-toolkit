"""Status-based suggested reply templates for Order Desk support tickets."""


def build_suggested_reply(order: dict | None) -> str:
    """Return an editable suggested reply based on the customer's latest order status."""
    if not order:
        return (
            "Hi! Thanks for reaching out to Daily Brew. Could you please share your order ID "
            "(e.g. DB10231) so we can look up your shipment right away?"
        )

    name = order["customer_name"]
    order_id = order["order_id"]
    status = order["status"]
    courier = order.get("courier") or "our courier partner"
    awb = order.get("awb") or "pending"
    items = order.get("items") or "your items"

    if status == "packed":
        return (
            f"Hi {name}, thanks for checking in! Your order {order_id} ({items}) is packed and "
            "ready for dispatch. Orders ship within 1–2 business days, and you'll receive your "
            "tracking link as soon as the courier picks it up."
        )
    if status == "shipped":
        if order.get("is_delayed"):
            return (
                f"Hi {name}, we're sorry for the delay on your order {order_id} ({items}). "
                f"It was shipped via {courier} (AWB: {awb}) and appears to be taking longer than usual. "
                "We are escalating this with the courier team right now and will update you shortly."
            )
        return (
            f"Hi {name}, your order {order_id} ({items}) has been shipped via {courier} "
            f"(AWB: {awb}). Delivery typically takes 3–7 business days depending on your pin code."
        )
    if status == "delivered":
        return (
            f"Hi {name}, our records show your order {order_id} ({items}) was delivered via "
            f"{courier} (AWB: {awb}). If you haven't received the package or if anything arrived "
            "damaged, please let us know within 48 hours so we can arrange a replacement or refund."
        )
    if status == "returned":
        return (
            f"Hi {name}, your order {order_id} ({items}) was marked as returned by {courier} "
            f"(AWB: {awb}). Would you like us to process a full refund or re-ship to your address?"
        )
    return (
        f"Hi {name}, we're checking on your order {order_id} ({items}) and will get back to you shortly."
    )
