document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const resultSection = document.getElementById('resultSection');
    const uploadSection = document.querySelector('.upload-section');
    const markdownOutput = document.getElementById('markdownOutput');
    const copyBtn = document.getElementById('copyBtn');
    const resetBtn = document.getElementById('resetBtn');

    // Automatically detect if running locally (file:// or localhost) or online on GitHub Pages
    const isLocal = window.location.protocol === 'file:' || window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const API_URL = isLocal ? 'http://127.0.0.1:8000/upload' : 'https://shmarkitdown.onrender.com/upload';

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Highlight drop zone when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });

    function highlight(e) {
        dropZone.classList.add('dragover');
    }

    function unhighlight(e) {
        dropZone.classList.remove('dragover');
    }

    // Handle dropped files
    dropZone.addEventListener('drop', handleDrop, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    // Handle file input change
    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            uploadFile(files[0]);
        }
    }

    async function uploadFile(file) {
        // Show loading state
        loadingOverlay.classList.add('active');

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'An error occurred during conversion.');
            }

            const data = await response.json();
            
            // Show result
            markdownOutput.textContent = data.markdown;
            
            // Hide upload, show result
            uploadSection.classList.add('hidden');
            resultSection.classList.remove('hidden');
        } catch (error) {
            let msg = error.message;
            if (msg.includes('Failed to fetch') || msg.includes('NetworkError')) {
                msg = 'Conversion timed out or connection dropped. Render free tier has a 30-second limit per request, which can cause large or complex files to time out. Please try a smaller file or try again.';
            }
            alert(`Error: ${msg}`);
        } finally {
            // Hide loading state
            loadingOverlay.classList.remove('active');
            // Reset file input
            fileInput.value = '';
        }
    }

    // Handle Copy to Clipboard
    copyBtn.addEventListener('click', async () => {
        const textToCopy = markdownOutput.textContent;
        try {
            await navigator.clipboard.writeText(textToCopy);
            
            // Update button UI temporarily
            const originalHTML = copyBtn.innerHTML;
            copyBtn.innerHTML = `
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="20 6 9 17 4 12"></polyline>
                </svg>
                Copied!
            `;
            copyBtn.classList.add('copied');
            
            setTimeout(() => {
                copyBtn.innerHTML = originalHTML;
                copyBtn.classList.remove('copied');
            }, 2000);
        } catch (err) {
            alert('Failed to copy text. Please try selecting it manually.');
        }
    });

    // Handle Reset
    resetBtn.addEventListener('click', () => {
        resultSection.classList.add('hidden');
        uploadSection.classList.remove('hidden');
        markdownOutput.textContent = '';
    });
});
