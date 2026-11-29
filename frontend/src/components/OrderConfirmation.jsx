export default function OrderConfirmation({
    order,
    onDismiss
}) {
    return (
        <div className="rounded-xl border border-[#E4E8E2] p-4 space-y-2">
            <h3 className="font-semibold">Demo order placed!</h3>

            <p className="text-sm">
                Order ID: #{order.id}
            </p>

            <p className="text-sm">
                Status: {order.status}
            </p>

            <button
                type="button"
                onClick={onDismiss}
                className="text-sm font-medium text-[#315A49]"
            >
                Start another demo order
            </button>
        </div>
    )
}