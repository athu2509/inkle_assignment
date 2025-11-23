async function planTrip() {
    const input = document.getElementById('placeInput');
    const place = input.value.trim();

    if (!place) return;

    const loading = document.getElementById('loading');
    const resultDiv = document.getElementById('result');
    const resultText = document.getElementById('resultText');

    // Reset UI
    loading.classList.remove('hidden');
    resultDiv.classList.add('hidden');
    resultText.textContent = '';

    try {
        const response = await fetch(`/plan?place=${encodeURIComponent(place)}`);
        const data = await response.json();

        if (response.ok) {
            resultText.textContent = data.summary || JSON.stringify(data, null, 2);
        } else {
            resultText.textContent = `Error: ${data.detail?.error || 'Something went wrong'}`;
        }
    } catch (error) {
        resultText.textContent = `Error: ${error.message}`;
    } finally {
        loading.classList.add('hidden');
        resultDiv.classList.remove('hidden');
    }
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        planTrip();
    }
}
