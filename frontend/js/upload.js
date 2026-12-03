const API_BASE_URL = window.API_BASE_URL;

document.addEventListener("DOMContentLoaded", function () {

    const pdfFile = document.getElementById("pdfFile");
    const browseButton = document.getElementById("browseButton");
    const uploadButton = document.getElementById("uploadButton");

    const selectedFile = document.getElementById("selectedFile");
    const uploadMessage = document.getElementById("uploadStatus");

    const progressContainer =
        document.getElementById("uploadProgressContainer");

    const progressBar =
        document.getElementById("uploadProgress");

    let selectedPDF = null;


    // Validate required elements
    if (
        !pdfFile ||
        !browseButton ||
        !uploadButton ||
        !selectedFile ||
        !uploadMessage ||
        !progressContainer ||
        !progressBar
    ) {
        console.error("Required upload HTML elements are missing.");
        return;
    }


    // OPEN FILE BROWSER
    browseButton.addEventListener("click", function () {

        pdfFile.click();

    });


    // FILE SELECTION
    pdfFile.addEventListener("change", function () {

        if (pdfFile.files.length > 0) {

            selectFile(pdfFile.files[0]);

        }

    });


    // VALIDATE PDF
    function selectFile(file) {

        showMessage("", "");

        progressContainer.style.display = "none";

        if (
            file.type !== "application/pdf" &&
            !file.name.toLowerCase().endsWith(".pdf")
        ) {

            showMessage(
                "Please select a valid PDF file.",
                "error"
            );

            resetSelection();

            return;
        }


        if (file.size === 0) {

            showMessage(
                "The selected PDF is empty.",
                "error"
            );

            resetSelection();

            return;
        }


        selectedPDF = file;

        const fileSize =
            (file.size / (1024 * 1024)).toFixed(2);


        selectedFile.textContent =
            `Selected: ${file.name} (${fileSize} MB)`;

        selectedFile.style.display = "block";


        // SHOW UPLOAD BUTTON
        uploadButton.style.display = "inline-block";

        uploadButton.disabled = false;

    }


    // RESET SELECTION
    function resetSelection() {

        selectedPDF = null;

        pdfFile.value = "";

        selectedFile.textContent = "";

        selectedFile.style.display = "none";

        uploadButton.disabled = true;

        uploadButton.style.display = "none";

    }


    // UPLOAD BUTTON CLICK
    uploadButton.addEventListener("click", function () {

        if (!selectedPDF) {

            showMessage(
                "Please select a PDF first.",
                "error"
            );

            return;
        }

        uploadPDF();

    });


    // UPLOAD PDF
    function uploadPDF() {

        const formData = new FormData();

        // Backend expects upload_file
        formData.append("upload_file", selectedPDF);


        const xhr = new XMLHttpRequest();

        xhr.open(
            "POST",
            `${API_BASE_URL}/upload_pdf`
        );


        // DISABLE BUTTONS
        uploadButton.disabled = true;

        browseButton.disabled = true;


        showMessage(
            "Uploading and processing your PDF...",
            ""
        );


        // SHOW PROGRESS
        progressContainer.style.display = "flex";

        progressBar.style.width = "0%";

        progressBar.textContent = "0%";


        // UPLOAD PROGRESS
        xhr.upload.addEventListener("progress", function (event) {

            if (event.lengthComputable) {

                const percentage = Math.round(
                    (event.loaded / event.total) * 100
                );

                progressBar.style.width =
                    percentage + "%";

                progressBar.textContent =
                    percentage + "%";

            }

        });


        // REQUEST COMPLETED
        xhr.addEventListener("load", function () {

            browseButton.disabled = false;

            let response = {};


            try {

                response = JSON.parse(xhr.responseText);

            } catch (error) {

                showMessage(
                    "Invalid response received from server.",
                    "error"
                );

                uploadButton.disabled = false;

                return;
            }


            // SUCCESS
            if (
                xhr.status >= 200 &&
                xhr.status < 300 &&
                response.status === "success"
            ) {

                progressBar.style.width = "100%";

                progressBar.textContent = "100%";


                showMessage(
                    response.message ||
                    "PDF uploaded and processed successfully!",
                    "success"
                );


                selectedFile.textContent =
                    `Uploaded: ${response.filename || selectedPDF.name}`;


                selectedPDF = null;

                pdfFile.value = "";


                uploadButton.disabled = true;

                uploadButton.style.display = "none";


                // REFRESH DOCUMENT LIST
                if (typeof loadDocuments === "function") {

                    loadDocuments();

                }


                // SUCCESS POPUP
                alert(
                    "Success! PDF uploaded and processed successfully."
                );


            } else {

                // SERVER ERROR
                const errorMessage =
                    typeof response.detail === "string"
                        ? response.detail
                        : JSON.stringify(
                            response.detail ||
                            response.message ||
                            "PDF upload failed."
                        );


                showMessage(
                    errorMessage,
                    "error"
                );


                uploadButton.disabled = false;

                alert(errorMessage);

            }

        });


        // NETWORK ERROR
        xhr.addEventListener("error", function () {

            browseButton.disabled = false;

            uploadButton.disabled = false;


            showMessage(
                "Unable to connect to the backend. Please check the server.",
                "error"
            );

        });


        // UPLOAD CANCELLED
        xhr.addEventListener("abort", function () {

            browseButton.disabled = false;

            uploadButton.disabled = false;


            showMessage(
                "Upload was cancelled.",
                "error"
            );

        });


        // SEND REQUEST
        xhr.send(formData);

    }


    // DISPLAY STATUS MESSAGE
    function showMessage(message, type) {

        uploadMessage.textContent = message;

        uploadMessage.className = "upload-status mb-3";


        if (type === "success") {

            uploadMessage.classList.add("success-message");

        }

        if (type === "error") {

            uploadMessage.classList.add("error-message");

        }

    }

});