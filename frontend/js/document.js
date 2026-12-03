const DOCUMENT_API_URL = window.API_BASE_URL;

document.addEventListener("DOMContentLoaded", function () {

    const documentList = document.getElementById("documentList");
    const totalDocuments = document.getElementById("totalDocuments");
    const refreshButton = document.getElementById("refreshDocuments");
    const documentMessage = document.getElementById("documentMessage");


    // Load documents when page loads
    loadDocuments();


    // Refresh documents
    if (refreshButton) {
        refreshButton.addEventListener("click", loadDocuments);
    }


    // =================================
    // LOAD DOCUMENTS
    // =================================

    async function loadDocuments() {

        documentList.innerHTML = `
            <tr>
                <td colspan="3" class="text-center">
                    Loading documents...
                </td>
            </tr>
        `;

        try {

            const response = await fetch(
                `${DOCUMENT_API_URL}/get_documents`
            );

            if (!response.ok) {
                throw new Error("Unable to fetch documents.");
            }

            const data = await response.json();

            const documents = data.documents || [];

            // Update total document count
            if (totalDocuments) {
                totalDocuments.textContent =
                    data.total_documents ?? documents.length;
            }

            documentList.innerHTML = "";


            // No documents found
            if (documents.length === 0) {

                documentList.innerHTML = `
                    <tr>
                        <td colspan="3" class="text-center text-muted">
                            No documents uploaded yet.
                        </td>
                    </tr>
                `;

                return;
            }


            // Display documents
            documents.forEach(function (docItem) {

                const row = documentList.insertRow();

                const nameCell = row.insertCell();
                const chunkCell = row.insertCell();
                const actionCell = row.insertCell();


                const name = docItem.filename || "Unnamed document";
                const chunks = docItem.total_chunks ?? 0;


                // Document name
                nameCell.textContent = name;
                nameCell.classList.add("document-name");


                // Total chunks
                chunkCell.textContent = chunks;


                // =================================
                // ACTION CONTAINER
                // =================================

                const actionGroup = document.createElement("div");

                actionGroup.className = "document-actions";


                // =================================
                // VIEW DOCUMENT ICON
                // =================================

                const viewButton = document.createElement("button");

                viewButton.type = "button";
                viewButton.className = "view-icon";
                viewButton.title = "View Document";
                viewButton.setAttribute("aria-label", "View document");

                viewButton.innerHTML = `
                    <svg xmlns="http://www.w3.org/2000/svg"
                        width="19"
                        height="19"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round">

                        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/>

                        <circle cx="12" cy="12" r="3"/>

                    </svg>
                `;


                viewButton.addEventListener("click", function () {

                    if (docItem.file_url) {

                        window.open(
                            docItem.file_url,
                            "_blank",
                            "noopener,noreferrer"
                        );

                    } else {

                        alert("Document URL is not available.");

                    }

                });


                // =================================
                // DELETE DOCUMENT BUTTON
                // =================================

                const deleteButton = document.createElement("button");

                deleteButton.type = "button";
                deleteButton.textContent = "Delete";
                deleteButton.className = "btn btn-danger btn-sm";


                deleteButton.addEventListener("click", function () {

                    deleteDocument(name, deleteButton);

                });


                // Append buttons
                actionGroup.appendChild(viewButton);
                actionGroup.appendChild(deleteButton);

                actionCell.appendChild(actionGroup);

            });


        } catch (error) {

            console.error("Document loading error:", error);

            documentList.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center text-danger">
                        Unable to load documents. Check backend connection.
                    </td>
                </tr>
            `;

        }

    }



    // =================================
    // DELETE DOCUMENT
    // =================================

    async function deleteDocument(filename, button) {

        const confirmation = confirm(
            `Are you sure you want to delete "${filename}"?`
        );

        if (!confirmation) {
            return;
        }


        button.disabled = true;
        button.textContent = "Deleting...";


        try {

            const response = await fetch(
                `${DOCUMENT_API_URL}/delete_documents/${encodeURIComponent(filename)}`,
                {
                    method: "DELETE"
                }
            );


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    data.message ||
                    "Document deletion failed."
                );

            }


            // Success message
            documentMessage.textContent =
                data.message || "Document deleted successfully.";

            documentMessage.className = "success-message mb-3";


            // Reload document list
            await loadDocuments();


        } catch (error) {

            console.error("Document deletion error:", error);

            documentMessage.textContent = error.message;

            documentMessage.className = "error-message mb-3";


            button.disabled = false;
            button.textContent = "Delete";

        }

    }



    // =================================
    // MAKE FUNCTION ACCESSIBLE TO UPLOAD.JS
    // =================================

    window.loadDocuments = loadDocuments;

});