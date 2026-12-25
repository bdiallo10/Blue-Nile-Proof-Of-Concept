
"use client";

import { FormEvent, useEffect, useRef, useState } from "react";


// ==========================================
// TYPES
// ==========================================

type PendingIntent =
  | "order_status"
  | "return_status"
  | null;


type Message = {
  role: "user" | "assistant";
  content: string;
  escalate?: boolean;
};


type ChatResponse = {
  response: string;
  pending_intent: PendingIntent;
  escalate: boolean;
};


// ==========================================
// CONFIGURATION
// ==========================================

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "https://blue-nile-proof-of-concept.onrender.com";

const SUPPORT_PHONE =
  process.env.NEXT_PUBLIC_SUPPORT_PHONE || "";

const MAX_INPUT_LENGTH = 2000;


// ==========================================
// CHATBOT COMPONENT
// ==========================================

export default function Chatbot() {

  const [isOpen, setIsOpen] = useState(false);

  const [input, setInput] = useState("");

  const [loading, setLoading] = useState(false);

  const [pendingIntent, setPendingIntent] =
    useState<PendingIntent>(null);

  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hello! I'm your AI Personal Jeweler. " +
        "I can help you find jewelry within your budget, " +
        "answer questions about products and policies, " +
        "and check synthetic order or return statuses. " +
        "How can I assist you today?",
    },
  ]);

  const messagesEndRef = useRef<HTMLDivElement>(null);


// ==========================================
// AUTO SCROLL
// ==========================================

  useEffect(() => {

    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({
        behavior: "smooth",
      });
    }

  }, [messages, loading, isOpen]);


// ==========================================
// SEND MESSAGE
// ==========================================

  const sendMessage = async (
    event: FormEvent<HTMLFormElement>
  ) => {

    event.preventDefault();

    const customerMessage = input.trim();

    if (
      !customerMessage ||
      loading ||
      customerMessage.length > MAX_INPUT_LENGTH
    ) {
      return;
    }

    // Display customer message

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: customerMessage,
      },
    ]);

    setInput("");
    setLoading(true);

    try {

      // Send message and conversation state to FastAPI

      const response = await fetch(
        `${API_URL}/api/chat`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            message: customerMessage,
            pending_intent: pendingIntent,
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Chat request failed.");
      }

      const data: ChatResponse = await response.json();

      if (typeof data.response !== "string") {
        throw new Error("Invalid chatbot response.");
      }

      // Update conversation state

      setPendingIntent(data.pending_intent ?? null);

      // Display assistant response and escalation option

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.response,
          escalate: data.escalate === true,
        },
      ]);

    } catch {

      // Controlled error response

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content:
            "I'm sorry, I'm experiencing a temporary " +
            "technical issue. Please try again shortly " +
            "or contact Blue Nile customer service.",
          escalate: true,
        },
      ]);

    } finally {

      setLoading(false);

    }
  };


// ==========================================
// RESET CONVERSATION
// ==========================================

  const resetConversation = () => {

    if (loading) return;

    setMessages([
      {
        role: "assistant",
        content:
          "Hello! I'm your AI Personal Jeweler. " +
          "How can I assist you today?",
      },
    ]);

    setPendingIntent(null);
    setInput("");
  };


// ==========================================
// CHATBOT INTERFACE
// ==========================================

  return (

    <div className="fixed bottom-5 right-5 z-50">

      {/* CHATBOT LAUNCH BUTTON */}

      {!isOpen && (

        <button
          onClick={() => setIsOpen(true)}
          className="
            rounded-full
            bg-[#102c46]
            px-5 py-3
            text-sm font-medium text-white
            shadow-lg
            transition
            hover:bg-[#1b4669]
          "
        >
          💬 AI Personal Jeweler
        </button>

      )}


      {/* CHATBOT WINDOW */}

      {isOpen && (

        <section
          aria-label="AI Personal Jeweler"
          className="
            flex
            h-[580px]
            max-h-[85dvh]
            w-[380px]
            max-w-[calc(100vw-40px)]
            flex-col
            overflow-hidden
            rounded-xl
            border border-gray-200
            bg-white
            shadow-2xl
          "
        >

          {/* HEADER */}

          <div
            className="
              flex items-center justify-between
              bg-[#102c46]
              px-4 py-3
              text-white
            "
          >

            <div>

              <h2 className="text-base font-semibold">
                AI Personal Jeweler
              </h2>

              <p className="text-xs text-gray-300">
                AI-powered shopping assistant
              </p>

            </div>

            <div className="flex items-center gap-3">

              <button
                onClick={resetConversation}
                disabled={loading}
                title="Start new conversation"
                aria-label="Start new conversation"
                className="
                  text-xl
                  hover:text-gray-300
                  disabled:opacity-50
                "
              >
                ↻
              </button>

              <button
                onClick={() => setIsOpen(false)}
                aria-label="Close chatbot"
                className="text-2xl hover:text-gray-300"
              >
                ×
              </button>

            </div>

          </div>


          {/* RESPONSIBLE AI DISCLAIMER */}

          <div
            className="
              border-b border-amber-200
              bg-amber-50
              px-4 py-3
              text-[11px]
              leading-relaxed
              text-amber-900
            "
          >

            <p className="mb-1 font-semibold">
              AI Transparency & Privacy Notice
            </p>

            <p>
              This is an educational AI proof of concept,
              not an official Blue Nile service.
              Responses may contain inaccuracies.
              Only sample and synthetic data should be used.
              Do not enter real personal, financial,
              or order information.
            </p>

          </div>


          {/* CHAT MESSAGES */}

          <div
            role="log"
            aria-live="polite"
            className="
              flex-1
              space-y-4
              overflow-y-auto
              bg-gray-50
              p-4
            "
          >

            {messages.map((message, index) => (

              <div
                key={index}
                className={`flex ${
                  message.role === "user"
                    ? "justify-end"
                    : "justify-start"
                }`}
              >

                <div
                  className={`
                    max-w-[88%]
                    break-words
                    rounded-xl
                    px-4 py-3
                    text-sm
                    leading-relaxed
                    ${
                      message.role === "user"
                        ? "bg-[#102c46] text-white"
                        : "border border-gray-200 bg-white text-gray-800"
                    }
                  `}
                >

                  {/* ASSISTANT IDENTIFICATION */}

                  {message.role === "assistant" && (

                    <p
                      className="
                        mb-1
                        text-[10px]
                        font-semibold
                        uppercase
                        tracking-wide
                        text-gray-500
                      "
                    >
                      AI Personal Jeweler
                    </p>

                  )}


                  {/* MESSAGE CONTENT */}

                  <p className="whitespace-pre-wrap">
                    {message.content}
                  </p>


                  {/* HUMAN ESCALATION */}

                  {message.role === "assistant" &&
                    message.escalate && (

                    <div
                      className="
                        mt-3
                        border-t border-gray-200
                        pt-3
                      "
                    >

                      <p
                        className="
                          mb-2
                          text-xs
                          font-semibold
                          text-gray-700
                        "
                      >
                        Human assistance recommended
                      </p>

                      {SUPPORT_PHONE ? (

                        <a
                          href={`tel:${SUPPORT_PHONE}`}
                          className="
                            flex
                            items-center
                            justify-center
                            gap-2
                            rounded-md
                            bg-[#102c46]
                            px-3 py-2
                            text-center
                            text-xs
                            font-medium
                            text-white
                            transition
                            hover:bg-[#1b4669]
                          "
                        >
                          ☎ Call Blue Nile Customer Service
                        </a>

                      ) : (

                        <a
                          href="https://www.bluenile.com/"
                          target="_blank"
                          rel="noopener noreferrer"
                          className="
                            block
                            rounded-md
                            bg-[#102c46]
                            px-3 py-2
                            text-center
                            text-xs
                            font-medium
                            text-white
                            hover:bg-[#1b4669]
                          "
                        >
                          Visit Official Blue Nile Website
                        </a>

                      )}

                      <p
                        className="
                          mt-2
                          text-[10px]
                          text-gray-500
                        "
                      >
                        This chatbot cannot transfer your
                        conversation to a human representative.
                      </p>

                    </div>

                  )}

                </div>

              </div>

            ))}


            {/* LOADING INDICATOR */}

            {loading && (

              <div className="flex justify-start">

                <div
                  className="
                    rounded-xl
                    border border-gray-200
                    bg-white
                    px-4 py-3
                    text-sm text-gray-500
                  "
                >

                  <span className="animate-pulse">
                    AI Personal Jeweler is thinking...
                  </span>

                </div>

              </div>

            )}

            <div ref={messagesEndRef} />

          </div>


          {/* ORDER LOOKUP STATE */}

          {pendingIntent && (

            <div
              className="
                flex items-center justify-between
                border-t border-blue-100
                bg-blue-50
                px-4 py-2
                text-xs text-blue-900
              "
            >

              <span>
                {pendingIntent === "order_status"
                  ? "Order status lookup"
                  : "Return status lookup"}
              </span>

              <button
                disabled={loading}
                onClick={() => {

                  setPendingIntent(null);
                  setInput("");

                  setMessages((previous) => [
                    ...previous,
                    {
                      role: "assistant",
                      content:
                        "Order lookup cancelled. " +
                        "How else can I assist you?",
                    },
                  ]);

                }}
                className="
                  font-medium
                  underline
                  disabled:opacity-50
                "
              >
                Cancel
              </button>

            </div>

          )}


          {/* MESSAGE INPUT */}

          <form
            onSubmit={sendMessage}
            className="border-t bg-white p-3"
          >

            <div className="flex items-center gap-2">

              <input
                type="text"
                value={input}
                onChange={(event) =>
                  setInput(event.target.value)
                }
                maxLength={MAX_INPUT_LENGTH}
                disabled={loading}
                aria-label="Customer message"
                placeholder={
                  pendingIntent
                    ? "Enter order number (ORD1001)"
                    : "Ask your AI Personal Jeweler..."
                }
                className="
                  min-w-0
                  flex-1
                  rounded-lg
                  border border-gray-300
                  px-3 py-2
                  text-sm
                  text-gray-800
                  outline-none
                  focus:border-[#102c46]
                  disabled:bg-gray-100
                "
              />

              <button
                type="submit"
                disabled={loading || !input.trim()}
                className="
                  rounded-lg
                  bg-[#102c46]
                  px-4 py-2
                  text-sm
                  font-medium
                  text-white
                  hover:bg-[#1b4669]
                  disabled:cursor-not-allowed
                  disabled:opacity-50
                "
              >
                Send
              </button>

            </div>

            <div
              className="
                mt-2
                flex justify-between
                text-[10px]
                text-gray-500
              "
            >

              <span>AI-generated responses</span>

              <span>
                {input.length}/{MAX_INPUT_LENGTH}
              </span>

            </div>

          </form>


          {/* CUSTOMER SERVICE FOOTER */}

          <div
            className="
              border-t border-gray-100
              bg-white
              px-3 py-2
              text-center
            "
          >

            {SUPPORT_PHONE ? (

              <a
                href={`tel:${SUPPORT_PHONE}`}
                className="
                  text-xs
                  font-medium
                  text-[#102c46]
                  hover:underline
                "
              >
                Need human assistance? Contact Customer Service
              </a>

            ) : (

              <a
                href="https://www.bluenile.com/"
                target="_blank"
                rel="noopener noreferrer"
                className="
                  text-xs
                  font-medium
                  text-[#102c46]
                  hover:underline
                "
              >
                Need human assistance? Visit Blue Nile
              </a>

            )}

          </div>

        </section>

      )}

    </div>

  );
}