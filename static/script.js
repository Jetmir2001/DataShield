
const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");
const fileMessage = document.getElementById("fileMessage");
const results = document.getElementById("results");


// --------------------------------------------------
// UPLOAD AND ANALYZE DATASET
// --------------------------------------------------

uploadButton.addEventListener("click", async function () {

    const file = fileInput.files[0];

    if (!file) {
        fileMessage.textContent = "Please select a file first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {

        uploadButton.disabled = true;
        uploadButton.textContent = "Analyzing...";
        fileMessage.textContent = "Uploading your dataset...";

        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Upload failed.");
        }

        if (!data.validation || !data.validation.quality_score) {
            throw new Error("Quality score was not included.");
        }

        fileMessage.textContent = data.message;
        results.hidden = false;

        // Display dataset statistics
        document.getElementById("totalRows").textContent =
            data.total_rows;

        document.getElementById("totalColumns").textContent =
            data.total_columns;

        // Display missing values
        const missingContainer =
            document.getElementById("missingValues");

        missingContainer.replaceChildren();

        for (const [column, count] of Object.entries(data.missing_values)) {

            const paragraph = document.createElement("p");

            paragraph.textContent =
                `${column}: ${count} missing values`;

            missingContainer.appendChild(paragraph);
        }

        // Display dataset preview
        displayPreview(data.preview, data.columns);

        // Display quality score
        const quality = data.validation.quality_score;

        document.getElementById("qualityScore").textContent =
            `${quality.score}/100`;

        document.getElementById("qualityRating").textContent =
            quality.rating;

        document.getElementById("qualityPenalty").textContent =
            `Total penalty: ${quality.penalty} points`;

        // Display individual validation results
        displayValidationResults(data.validation);

        // Display analytics dashboard
        displayAnalytics(data);

    } catch (error) {

        console.error("Upload error:", error);

        fileMessage.textContent = error.message;

        results.hidden = true;

    } finally {

        uploadButton.disabled = false;
        uploadButton.textContent = "Upload and Analyze";
    }
});


// --------------------------------------------------
// DISPLAY SPREADSHEET PREVIEW
// --------------------------------------------------

function displayPreview(rows, columns) {

    const previewContainer =
        document.getElementById("previewTable");

    previewContainer.replaceChildren();

    const table = document.createElement("table");

    const header = document.createElement("tr");

    columns.forEach(column => {

        const th = document.createElement("th");

        th.textContent = column;

        header.appendChild(th);
    });

    table.appendChild(header);

    rows.forEach(row => {

        const tr = document.createElement("tr");

        columns.forEach(column => {

            const td = document.createElement("td");

            td.textContent = row[column] ?? "";

            tr.appendChild(td);
        });

        table.appendChild(tr);
    });

    previewContainer.appendChild(table);
}


// --------------------------------------------------
// DISPLAY VALIDATION RESULTS
// --------------------------------------------------

function displayValidationResults(validation) {

    const container =
        document.getElementById("validationResults");

    container.replaceChildren();

    // Duplicate rows
    createValidationCard(
        container,
        "Duplicate Rows",
        validation.duplicates.count,
        validation.duplicates.rows
    );

    // Missing values
    const missingCount = Object.values(validation.missing_values)
        .reduce((total, count) => total + count, 0);

    createValidationCard(
        container,
        "Missing Values",
        missingCount,
        []
    );

    // Invalid emails
    createValidationCard(
        container,
        "Invalid Emails",
        validation.invalid_emails.count,
        validation.invalid_emails.rows
    );

    // Invalid ages
    createValidationCard(
        container,
        "Invalid Ages",
        validation.invalid_ages.count,
        validation.invalid_ages.rows
    );
}


// --------------------------------------------------
// CREATE VALIDATION CARDS
// --------------------------------------------------

function createValidationCard(container, title, count, rows) {

    const card = document.createElement("div");

    card.className = "validation-card";

    const heading = document.createElement("h4");

    heading.textContent = title;

    const result = document.createElement("p");

    if (count === 0) {

        result.textContent = "No problems detected";

        result.className = "validation-good";

    } else {

        result.textContent = `${count} issue(s) detected`;

        result.className = "validation-bad";
    }

    card.appendChild(heading);
    card.appendChild(result);

    if (rows && rows.length > 0) {

        const rowText = document.createElement("p");

        rowText.textContent =
            "Affected rows: " + rows.join(", ");

        card.appendChild(rowText);
    }

    container.appendChild(card);
}


// --------------------------------------------------
// CLEAN AND DOWNLOAD DATASET
// --------------------------------------------------

const cleanButton = document.getElementById("cleanButton");

const cleaningMessage =
    document.getElementById("cleaningMessage");


cleanButton.addEventListener("click", async function () {

    const file = fileInput.files[0];

    if (!file) {

        cleaningMessage.textContent =
            "Please upload a dataset first.";

        return;
    }

    cleanButton.disabled = true;

    cleaningMessage.textContent =
        "Cleaning your dataset...";

    try {

        const formData = new FormData();

        formData.append("file", file);

        const response = await fetch("/clean", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                errorData.error || "Cleaning failed."
            );
        }

        const blob = await response.blob();

        // Create a temporary download URL
        const downloadUrl = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = downloadUrl;

        link.download = file.name.replace(
            /\.(csv|xlsx)$/i,
            "_cleaned.csv"
        );

        document.body.appendChild(link);

        link.click();

        link.remove();

        URL.revokeObjectURL(downloadUrl);

        cleaningMessage.textContent =
            "Dataset cleaned and downloaded successfully!";

    } catch (error) {

        cleaningMessage.textContent = error.message;

    } finally {

        cleanButton.disabled = false;
    }
});


// --------------------------------------------------
// ANALYTICS DASHBOARD
// --------------------------------------------------

let issuesChartInstance = null;

let missingChartInstance = null;


function displayAnalytics(data) {

    const validation = data.validation;

    // Calculate total missing values
    const missingCount = Object.values(validation.missing_values)
        .reduce((total, count) => total + count, 0);

    // Calculate issue categories
    const duplicateCount = validation.duplicates.count;

    const invalidEmailCount =
        validation.invalid_emails.count;

    const invalidAgeCount =
        validation.invalid_ages.count;

    // Calculate total issues
    const totalIssues =
        duplicateCount +
        missingCount +
        invalidEmailCount +
        invalidAgeCount;

    // Display total issues
    document.getElementById("totalIssues").textContent =
        totalIssues;

    // Display dashboard quality score
    document.getElementById("dashboardQuality").textContent =
        `${validation.quality_score.score}/100`;

    // Create charts
    createIssuesChart(
        duplicateCount,
        missingCount,
        invalidEmailCount,
        invalidAgeCount
    );

    createMissingChart(
        data.columns,
        data.missing_values
    );
}


// --------------------------------------------------
// ISSUES CHART
// --------------------------------------------------

function createIssuesChart(
    duplicates,
    missing,
    invalidEmails,
    invalidAges
) {

    const ctx = document.getElementById("issuesChart");

    // Destroy previous chart if it exists
    if (issuesChartInstance) {
        issuesChartInstance.destroy();
    }

    issuesChartInstance = new Chart(ctx, {

        type: "bar",

        data: {

            labels: [
                "Duplicates",
                "Missing Values",
                "Invalid Emails",
                "Invalid Ages"
            ],

            datasets: [{

                label: "Issues Detected",

                data: [
                    duplicates,
                    missing,
                    invalidEmails,
                    invalidAges
                ]
            }]
        },

        options: {

            responsive: true,

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}


// --------------------------------------------------
// MISSING VALUES CHART
// --------------------------------------------------

function createMissingChart(columns, missingValues) {

    const ctx = document.getElementById("missingChart");

    // Destroy previous chart if it exists
    if (missingChartInstance) {
        missingChartInstance.destroy();
    }

    const missingCounts = columns.map(column =>
        missingValues[column] || 0
    );

    missingChartInstance = new Chart(ctx, {

        type: "bar",

        data: {

            labels: columns,

            datasets: [{

                label: "Missing Values",

                data: missingCounts
            }]
        },

        options: {

            responsive: true,

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}
