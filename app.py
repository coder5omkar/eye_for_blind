from flask import Flask, render_template, request, jsonify, send_file
import os
from blip_model import BLIPCaptionGenerator
from tts_module import TextToSpeechEngine
from PIL import Image
import base64
from io import BytesIO
import uuid

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize models
print("Initializing Eye for Blind System...")
caption_generator = BLIPCaptionGenerator(model_size="base")
tts_engine = TextToSpeechEngine()
print("System initialized successfully!")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/caption', methods=['POST'])
def generate_caption():
    """Generate caption for uploaded image"""
    try:
        # Accept image from file upload ('image'), URL ('image_url'), or base64 data ('image_data')
        if ('image' not in request.files
                and 'image_url' not in request.form
                and 'image_data' not in request.form):
            return jsonify({'success': False, 'error': 'No image provided'})
        
        image_source = None
        
        # Handle file upload
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                image = Image.open(file.stream)
                image_source = image
        
        # Handle URL
        elif 'image_url' in request.form:
            image_url = request.form['image_url']
            if image_url:
                image_source = image_url
        
        # Handle base64
        elif 'image_data' in request.form:
            image_data = request.form['image_data']
            if image_data:
                image_source = image_data
        
        if not image_source:
            return jsonify({'success': False, 'error': 'Invalid image source'})
        
        # Get generation parameters
        max_length = int(request.form.get('max_length', 50))
        num_beams = int(request.form.get('num_beams', 5))
        temperature = float(request.form.get('temperature', 1.0))
        
        # Generate caption
        result = caption_generator.generate_caption(
            image_source=image_source,
            max_length=max_length,
            num_beams=num_beams,
            temperature=temperature
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/speak', methods=['POST'])
def speak_text():
    """Convert text to speech"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        language = data.get('language', 'en')
        slow = data.get('slow', False)
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'})
        
        success = tts_engine.text_to_speech(
            text=text,
            language=language,
            slow=slow,
            blocking=False
        )
        
        return jsonify({'success': success})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stop_speech', methods=['POST'])
def stop_speech():
    """Stop current speech"""
    try:
        tts_engine.stop_speech()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/model_info')
def get_model_info():
    """Get information about the loaded model"""
    try:
        model_info = caption_generator.get_model_info()
        languages = tts_engine.get_supported_languages()
        
        return jsonify({
            'success': True,
            'model_info': model_info,
            'supported_languages': languages
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': True,
        'tts_ready': True
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)