const CHAT_API_URL = window.API_BASE_URL;

document.addEventListener("DOMContentLoaded", function () {

    const questionInput = document.getElementById("questionInput");
    const sendButton = document.getElementById("sendQuestion");
    const chatMessages = document.getElementById("chatMessages");
    const clearChatButton = document.getElementById("clearChat");

    const STORAGE_KEY = "documind_chat_history";


    // =================================
    // LOAD SAVED CHAT
    // =================================

    loadChatHistory();


    // Send question on button click
    sendButton.addEventListener("click", sendQuestion);


    // Send question using Enter
    questionInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();

            sendQuestion();

        }

    });


    // =================================
    // CLEAR CHAT
    // =================================

    clearChatButton.addEventListener("click", function () {

        const confirmation = confirm(
            "Are you sure you want to clear this conversation?"
        );

        if (!confirmation) {
            return;
        }

        chatMessages.innerHTML = "";

        localStorage.removeItem(STORAGE_KEY);

        addMessage(
            "Hello! Upload a PDF document and ask me questions about its contents.",
            "ai"
        );

    });


    // =================================
    // SEND QUESTION
    // =================================

    async function sendQuestion() {

        const question = questionInput.value.trim();

        if (!question) {
            return;
        }


        // Display user question
        addMessage(question, "user");

        questionInput.value = "";

        sendButton.disabled = true;
        questionInput.disabled = true;


        const loadingMessage = addMessage(
            "Thinking... Please wait.",
            "ai"
        );


        try {

            const response = await fetch(
                `${CHAT_API_URL}/ask_question`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        question: question
                    })

                }
            );


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    data.message ||
                    "Unable to generate an answer."
                );

            }


            // Remove loading message
            loadingMessage.remove();


            // Display AI answer
            const answer = data.answer || "No answer received.";

            const answerElement = addMessage(answer, "ai");


            // Display sources
            if (data.sources && data.sources.length > 0) {

                const sourcesContainer = document.createElement("div");

                sourcesContainer.className = "message-sources";

                const heading = document.createElement("strong");

                heading.textContent = "Sources:";

                sourcesContainer.appendChild(heading);


                data.sources.forEach(function (source) {

                    const sourceItem = document.createElement("div");

                    const filename = source.filename || "Unknown document";

                    const section = source.section_name || "Unknown section";

                    const chunk = source.chunk_index ?? "N/A";

                    sourceItem.textContent =
                        `${filename} | ${section} | Chunk ${chunk}`;

                    sourcesContainer.appendChild(sourceItem);

                });


                answerElement.querySelector(".message-content")
                    .appendChild(sourcesContainer);

            }


            // Save chat after receiving answer
            saveChatHistory();


        } catch (error) {

            loadingMessage.remove();

            addMessage(
                "Error: " + error.message,
                "ai"
            );

            console.error("Chat error:", error);

            saveChatHistory();

        } finally {

            sendButton.disabled = false;

            questionInput.disabled = false;

            questionInput.focus();

        }

    }


    // =================================
    // ADD MESSAGE
    // =================================

    function addMessage(message, sender) {

        const messageWrapper = document.createElement("div");

        messageWrapper.className =
            sender === "user"
                ? "message user-message"
                : "message ai-message";


        const messageContent = document.createElement("div");

        messageContent.className = "message-content";

        messageContent.textContent = message;


        messageWrapper.appendChild(messageContent);

        chatMessages.appendChild(messageWrapper);

        chatMessages.scrollTop = chatMessages.scrollHeight;


        return messageWrapper;

    }


    // =================================
    // SAVE CHAT HISTORY
    // =================================

    function saveChatHistory() {

        const messages = [];

        const allMessages = chatMessages.querySelectorAll(".message");

        allMessages.forEach(function (messageElement) {

            const sender = messageElement.classList.contains("user-message")
                ? "user"
                : "ai";

            const messageContent =
                messageElement.querySelector(".message-content");

            if (!messageContent) {
                return;
            }

            messages.push({

                sender: sender,

                text: messageContent.childNodes[0]?.textContent || "",

                sources: Array.from(
                    messageContent.querySelectorAll(".message-sources div")
                ).map(function (source) {
                    return source.textContent;
                })

            });

        });


        localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify(messages)
        );

    }


    // =================================
    // RESTORE CHAT HISTORY
    // =================================

    function loadChatHistory() {

        const savedMessages = localStorage.getItem(STORAGE_KEY);

        if (!savedMessages) {

            addMessage(
                "Hello! Upload a PDF document and ask me questions about its contents.",
                "ai"
            );

            return;

        }


        try {

            const messages = JSON.parse(savedMessages);

            chatMessages.innerHTML = "";


            messages.forEach(function (message) {

                const messageElement = addMessage(
                    message.text,
                    message.sender
                );


                // Restore sources
                if (message.sources && message.sources.length > 0) {

                    const sourcesContainer =
                        document.createElement("div");

                    sourcesContainer.className = "message-sources";


                    const heading = document.createElement("strong");

                    heading.textContent = "Sources:";

                    sourcesContainer.appendChild(heading);


                    message.sources.forEach(function (source) {

                        const sourceItem = document.createElement("div");

                        sourceItem.textContent = source;

                        sourcesContainer.appendChild(sourceItem);

                    });


                    messageElement
                        .querySelector(".message-content")
                        .appendChild(sourcesContainer);

                }

            });


        } catch (error) {

            console.error("Chat history loading error:", error);

            localStorage.removeItem(STORAGE_KEY);

        }

    }

});