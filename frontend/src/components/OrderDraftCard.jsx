export default function OrderDraftCard({
    draft,
    loading,
    onConfirm,
    onCancel
}) {
    return (
        <div className="space-y-3 rounded-xl border border-[#E4E8E2] p-4">
            <h3 className="font-semibold">Review your order</h3>

            <p className="text-sm">{draft.product_name}</p>
            <p className="text-sm">Quantity: {draft.quantity}</p>
            <p className="text-sm">Unit price: S${draft.unit_price}</p>
            <p className="font-semibold">Total: S${draft.total_price}</p>

            <p className="text-xs text-[#65736A]">
                No order has been placed yet.
            </p>

            <div className="flex gap-2">
                <button
                    type="button"
                    disabled={loading}
                    onClick={onCancel}
                    className="rounded-lg border px-4 py-2 text-sm disabled:opacity-50"
                >
                    Cancel
                </button>

                <button
                    type="button"
                    disabled={loading}
                    onClick={onConfirm}
                    className="rounded-lg bg-[#315A49] px-4 py-2 text-sm text-white disabled:opacity-50"
                >
                    {loading ? "Processing..." : "Place demo order"}
                </button>
            </div>
        </div>
    );
}