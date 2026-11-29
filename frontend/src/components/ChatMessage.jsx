export default function ChatMessage({ message }) {
    return (
        <div className={`flex ${message.role === "user" ? "justify-end" : "justify-start"
            }`}
        >
            <p
                className={`max-w-[85%] whitespace-pre-wrap rounded-xl px-4 py-3 text-sm leading-relaxed ${message.role === "user"
                    ? "bg-[#EAF0EB]"
                    : "border border-[#E4E8E2] bg-white"
                    }`}
            >
                {message.content}
            </p>
        </div>
    )
}