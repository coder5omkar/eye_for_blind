// Global variables
let currentImageData = null;
let stream = null;

// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const generateBtn = document.getElementById('generateBtn');
const speakBtn = document.getElementById('speakBtn');
const stopBtn = document.getElementById('stopBtn');
const imagePreview = document.getElementById('imagePreview');
const captionText = document.getElementById('captionText');
const loading = document.getElementById('loading');

// Tab functionality
function openTab(tabName) {
    // Hide all tab contents
    const tabContents = document.getElementsByClassName('tab-content');
    for (let tab of tabContents) {
        tab.classList.remove('active');
    }
    
    // Remove active class from all buttons
    const tabButtons = document.getElementsByClassName('tab-button');
    for (let button of tabButtons) {
        button.classList.remove('active');
    }
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
    
    // Stop camera when switching tabs
    if (tabName !== 'camera-tab') {
        stopCamera();
    }
}

// File upload handling
uploadArea.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', handleFileUpload);

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.background = '#e3f2fd';
    uploadArea.style.borderColor = '#2196f3';
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.style.background = '';
    uploadArea.style.borderColor = '#007bff';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.background = '';
    uploadArea.style.borderColor = '#007bff';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

function handleFileUpload(event) {
    const file = event.target.files[0];
    if (file) {
        handleFileSelect(file);
    }
}

function handleFileSelect(file) {
    if (!file.type.match('image.*')) {
        alert('Please select an image file');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = function(e) {
        displayImagePreview(e.target.result);
        currentImageData = e.target.result;
        generateBtn.disabled = false;
    };
    reader.readAsDataURL(file);
}

// URL image loading
document.getElementById('loadUrl').addEventListener('click', loadImageFromUrl);

function loadImageFromUrl() {
    const url = document.getElementById('imageUrl').value.trim();
    if (!url) {
        alert('Please enter an image URL');
        return;
    }
    
    // Validate URL
    try {
        new URL(url);
    } catch (e) {
        alert('Please enter a valid URL');
        return;
    }
    
    displayImagePreview(url);
    currentImageData = url;
    generateBtn.disabled = false;
    
    // Preview in URL tab
    document.getElementById('urlPreview').innerHTML = `<img src="${url}" alt="URL Preview">`;
}

// Camera functionality
document.getElementById('startCamera').addEventListener('click', startCamera);
document.getElementById('stopCamera').addEventListener('click', stopCamera);
document.getElementById('captureBtn').addEventListener('click', captureImage);

async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 1280, height: 720 } 
        });
        const video = document.getElementById('video');
        video.srcObject = stream;
        
        document.getElementById('startCamera').disabled = true;
        document.getElementById('stopCamera').disabled = false;
        document.getElementById('captureBtn').disabled = false;
    } catch (err) {
        console.error('Error accessing camera:', err);
        alert('Unable to access camera. Please check permissions.');
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
        
        document.getElementById('startCamera').disabled = false;
        document.getElementById('stopCamera').disabled = true;
        document.getElementById('captureBtn').disabled = true;
    }
}

function captureImage() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const context = canvas.getContext('2d');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    const imageData = canvas.toDataURL('image/jpeg');
    displayImagePreview(imageData);
    currentImageData = imageData;
    generateBtn.disabled = false;
}

// Image preview
function displayImagePreview(imageSrc) {
    imagePreview.innerHTML = `<img src="${imageSrc}" alt="Preview">`;
}

// Settings sliders
const maxLengthSlider = document.getElementById('maxLength');
const numBeamsSlider = document.getElementById('numBeams');
const temperatureSlider = document.getElementById('temperature');

maxLengthSlider.addEventListener('input', () => {
    document.getElementById('maxLengthValue').textContent = maxLengthSlider.value;
});

numBeamsSlider.addEventListener('input', () => {
    document.getElementById('numBeamsValue').textContent = numBeamsSlider.value;
});

temperatureSlider.addEventListener('input', () => {
    document.getElementById('temperatureValue').textContent = temperatureSlider.value;
});

// Generate caption
generateBtn.addEventListener('click', generateCaption);

async function generateCaption() {
    if (!currentImageData) {
        alert('Please select an image first');
        return;
    }
    
    loading.style.display = 'block';
    captionText.textContent = '';
    generateBtn.disabled = true;
    
    try {
        const formData = new FormData();
        
        if (currentImageData.startsWith('data:image')) {
            formData.append('image_data', currentImageData);
        } else if (currentImageData.startsWith('http')) {
            formData.append('image_url', currentImageData);
        }
        
        formData.append('max_length', maxLengthSlider.value);
        formData.append('num_beams', numBeamsSlider.value);
        formData.append('temperature', temperatureSlider.value);
        
        const response = await fetch('/api/caption', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            captionText.textContent = result.caption;
            speakBtn.disabled = false;
        } else {
            captionText.textContent = `Error: ${result.error}`;
        }
        
    } catch (error) {
        captionText.textContent = `Network error: ${error.message}`;
    } finally {
        loading.style.display = 'none';
        generateBtn.disabled = false;
    }
}

// Text-to-speech
speakBtn.addEventListener('click', speakCaption);

async function speakCaption() {
    const text = captionText.textContent;
    if (!text || text === 'Description will appear here...') {
        alert('Please generate a description first');
        return;
    }
    
    const language = document.getElementById('language').value;
    
    try {
        const response = await fetch('/api/speak', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                language: language,
                slow: false
            })
        });
        
        const result = await response.json();
        if (!result.success) {
            alert('Error generating speech');
        }
    } catch (error) {
        alert('Network error');
    }
}

// Stop speech
stopBtn.addEventListener('click', stopSpeech);

async function stopSpeech() {
    try {
        await fetch('/api/stop_speech', {
            method: 'POST'
        });
    } catch (error) {
        console.error('Error stopping speech:', error);
    }
}

// System info
document.getElementById('infoBtn').addEventListener('click', toggleSystemInfo);

async function toggleSystemInfo() {
    const infoPanel = document.getElementById('infoPanel');
    
    if (infoPanel.style.display === 'none') {
        try {
            const response = await fetch('/api/model_info');
            const result = await response.json();
            
            if (result.success) {
                let html = '<div class="info-section">';
                html += '<h5>Model Information</h5>';
                for (const [key, value] of Object.entries(result.model_info)) {
                    html += `<p><strong>${key}:</strong> ${value}</p>`;
                }
                html += '</div>';
                
                html += '<div class="info-section">';
                html += '<h5>Supported Languages</h5>';
                for (const [code, name] of Object.entries(result.supported_languages)) {
                    html += `<span class="language-tag">${name} (${code})</span>`;
                }
                html += '</div>';
                
                document.getElementById('modelInfo').innerHTML = html;
                infoPanel.style.display = 'block';
            }
        } catch (error) {
            console.error('Error fetching system info:', error);
        }
    } else {
        infoPanel.style.display = 'none';
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    // Check system health
    fetch('/api/health')
        .then(response => response.json())
        .then(data => {
            console.log('System health:', data);
        })
        .catch(error => {
            console.error('Health check failed:', error);
        });
});