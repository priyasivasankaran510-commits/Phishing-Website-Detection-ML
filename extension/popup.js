const scanBtn = document.getElementById('scan-btn');
const resultDiv = document.getElementById('result');

// Fail gracefully if elements are missing
if (!scanBtn || !resultDiv) {
    console.error("Required HTML elements were not found.");
} else {
    scanBtn.addEventListener('click', () => {
        // Set a loading state while processing
        resultDiv.innerHTML = "Analyzing URL patterns...";
        resultDiv.style.backgroundColor = "#e0e0e0";
        resultDiv.style.color = "#333333";

        // Query the active browser tab to read the current URL
        chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
            if (!tabs || tabs.length === 0) {
                resultDiv.innerHTML = "Error: Active tab not found.";
                return;
            }

            const currentUrl = tabs[0].url;

            // Send a POST request to your Python Flask server API
            fetch('http://127.0.0.1:5000/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url: currentUrl })
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error("Server communication failed.");
                }
                return response.json();
            })
            .then(data => {
                // Update the UI card based on the Machine Learning API response status
                if (data.status === 'no_website') {
                    resultDiv.innerHTML = "🔍 No Website Found";
                    resultDiv.style.backgroundColor = "#757575"; // Neutral grey
                    resultDiv.style.color = "white";
                } else if (data.status === 'phishing') {
                    resultDiv.innerHTML = `⚠️ Phishing Detected (${data.confidence})`;
                    resultDiv.style.backgroundColor = "#d32f2f"; // Red
                    resultDiv.style.color = "white";
                } else if (data.status === 'safe') {
                    resultDiv.innerHTML = `✅ Website Appears Safe (${data.confidence})`;
                    resultDiv.style.backgroundColor = "#388e3c"; // Green
                    resultDiv.style.color = "white";
                } else if (data.status === 'system_page') {
                    resultDiv.innerHTML = "💻 Browser System Page";
                    resultDiv.style.backgroundColor = "#1976d2"; // Blue
                    resultDiv.style.color = "white";
                }
            })
            .catch(error => {
                console.error("Error:", error);
                resultDiv.innerHTML = "❌ Server Offline (Run api/app.py)";
                resultDiv.style.backgroundColor = "#ff9800"; // Alert Orange
                resultDiv.style.color = "white";
            });
        });
    });
}