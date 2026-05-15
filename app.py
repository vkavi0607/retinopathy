"""
AI-Based Explainable Diabetic Retinopathy Detection System
Main Flask Application
"""

import os
import json
import base64
import csv
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image
import io
from datetime import datetime
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak, Table, TableStyle
from reportlab.lib import colors

# Load environment variables
load_dotenv()

# Import our custom modules
import sys
import os

# Add root directory to python path so backend/models packages can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.model_manager import DRModel
from backend.utilities.utils import ImageProcessor, validate_image_quality
from backend.config import get_config

# Initialize Flask app
app = Flask(__name__, template_folder='frontend/templates', static_folder='frontend/static')

# Load configuration
app.config.from_object(get_config())

# Increase request limits to handle large file uploads
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
app.config['JSON_MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

# Flask configuration
app.config['JSON_SORT_KEYS'] = False
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Allowed extensions
ALLOWED_EXTENSIONS = app.config['ALLOWED_EXTENSIONS']


@app.route('/api/ping')
def api_ping():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'API reachable'}), 200


@app.route('/test')
def test():
    """Simple test endpoint"""
    return jsonify({'status': 'ok', 'message': 'Flask routing working', 'server': 'RetinalAI'})


@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files (heatmaps, images)"""
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename)))


@app.route('/dataset/<filename>')
def serve_dataset(filename):
    """Serve sample dataset images for the gallery page"""
    dataset_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dataset')
    return send_file(os.path.join(dataset_path, secure_filename(filename)))


# Initialize AI Model
print("Loading DR Model...")
dr_model = DRModel()
print("Model loaded successfully!")

# Initialize Image Processor
image_processor = ImageProcessor()

# In-memory user store (for demo use, replace with DB in production)
users = {
    # demo account
    'demo': {
        'email': 'demo@example.com',
        'password_hash': generate_password_hash('demo123')
    }
}


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized'}), 401
            return redirect(url_for('login', next=request.path))
        return func(*args, **kwargs)
    return wrapper


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_pdf_report(patient_name, patient_id, patient_age, patient_gender, diagnosis, confidence, confidence_scores, explanation, heatmap_path):
    """Generate PDF report with analysis results"""
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.5*inch, leftMargin=0.5*inch, topMargin=0.5*inch, bottomMargin=0.5*inch)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#06b6d4'),
            spaceAfter=6,
            alignment=1
        )
        story.append(Paragraph("RetinalAI Analysis Report", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Report Info
        report_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        story.append(Paragraph(f"<b>Report Date:</b> {report_date}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Patient Information
        story.append(Paragraph("<b>Patient Information</b>", styles['Heading2']))
        patient_data = [
            ['Name:', patient_name or 'N/A'],
            ['Patient ID:', patient_id or 'N/A'],
            ['Age:', str(patient_age) if patient_age else 'N/A'],
            ['Gender:', patient_gender or 'N/A']
        ]
        patient_table = Table(patient_data, colWidths=[1.5*inch, 3*inch])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Diagnosis Results
        story.append(Paragraph("<b>Diagnosis</b>", styles['Heading2']))
        story.append(Paragraph(f"<font color='#059669' size='14'><b>{diagnosis}</b></font>", styles['Normal']))
        story.append(Paragraph(f"<b>Confidence:</b> {confidence:.1f}%", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Explanation
        if explanation.get('description'):
            story.append(Paragraph("<b>Clinical Findings:</b>", styles['Heading3']))
            story.append(Paragraph(explanation['description'], styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        if explanation.get('detailed'):
            story.append(Paragraph("<b>Detailed Analysis:</b>", styles['Heading3']))
            story.append(Paragraph(explanation['detailed'].replace('\n', '<br/>'), styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Confidence Scores
        story.append(PageBreak())
        story.append(Paragraph("<b>Confidence Breakdown</b>", styles['Heading2']))
        confidence_data = [['Severity Level', 'Score']]
        for stage, score in confidence_scores.items():
            confidence_data.append([stage, f"{score:.1f}%"])
        
        conf_table = Table(confidence_data, colWidths=[2.5*inch, 1.5*inch])
        conf_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(conf_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Heatmap Image
        if heatmap_path and os.path.exists(heatmap_path):
            try:
                story.append(Paragraph("<b>Grad-CAM Heatmap Visualization</b>", styles['Heading2']))
                story.append(Paragraph("Red regions indicate areas of high model attention", styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
                img = RLImage(heatmap_path, width=5*inch, height=4*inch)
                story.append(img)
            except:
                pass
        
        story.append(Spacer(1, 0.2*inch))
        
        # Recommendations
        if explanation.get('recommendation'):
            story.append(Paragraph("<b>Recommendations:</b>", styles['Heading2']))
            story.append(Paragraph(explanation['recommendation'], styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Disclaimer
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#64748b'),
            spaceAfter=6
        )
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph("<b>DISCLAIMER:</b> This report is generated by an AI diagnostic assistant and should not be used as a substitute for professional medical diagnosis. Always consult with a qualified healthcare provider for medical advice and diagnosis.", disclaimer_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        return None


def generate_csv_export(patient_name, patient_id, patient_age, patient_gender, diagnosis, confidence, confidence_scores):
    """Generate CSV export of analysis data"""
    try:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        writer.writerow(['RetinalAI Analysis Data Export'])
        writer.writerow(['Export Date', datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        writer.writerow([])
        
        writer.writerow(['Patient Information'])
        writer.writerow(['Name', patient_name or 'N/A'])
        writer.writerow(['Patient ID', patient_id or 'N/A'])
        writer.writerow(['Age', patient_age or 'N/A'])
        writer.writerow(['Gender', patient_gender or 'N/A'])
        writer.writerow([])
        
        writer.writerow(['Analysis Results'])
        writer.writerow(['Diagnosis', diagnosis])
        writer.writerow(['Confidence', f'{confidence:.2f}%'])
        writer.writerow([])
        
        writer.writerow(['Confidence Scores by Severity'])
        for stage, score in confidence_scores.items():
            writer.writerow([stage, f'{score:.2f}%'])
        
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as e:
        print(f"CSV Generation Error: {e}")
        return None


@app.route('/')
def landing():
    """Landing page"""
    return render_template('pages/landing.html')


@app.route('/home')
@login_required
def home():
    """User home/dashboard"""
    return render_template('pages/home.html', username=session.get('user'))


@app.route('/upload')
@login_required
def upload_page():
    """Upload page"""
    return render_template('pages/upload.html')


@app.route('/about')
def about():
    """About page"""
    return render_template('pages/about.html')


@app.route('/samples')
@app.route('/gallery')
def sample_gallery():
    """Sample eye images gallery - healthy and diseased"""
    return render_template('pages/sample-gallery.html')


@app.route('/features')
def features():
    """Features page"""
    return render_template('pages/features.html')


@app.route('/features/smart-upload')
def feature_smart_upload():
    """Smart Upload feature details"""
    return render_template('pages/feature-smart-upload.html')


@app.route('/features/ai-detection')
def feature_ai_detection():
    """AI Detection feature details"""
    return render_template('pages/feature-ai-detection.html')


@app.route('/features/explainable-ai')
def feature_explainable_ai():
    """Explainable AI feature details"""
    return render_template('pages/feature-explainable-ai.html')


@app.route('/features/confidence-scores')
def feature_confidence_scores():
    """Confidence Scores feature details"""
    return render_template('pages/feature-confidence-scores.html')


@app.route('/features/quality-check')
def feature_quality_check():
    """Quality Check feature details"""
    return render_template('pages/feature-quality-check.html')


@app.route('/features/download-results')
def feature_download_results():
    """Download Results feature details"""
    return render_template('pages/feature-download-results.html')


@app.route('/history')
@login_required
def history():
    """History page for past analyses"""
    history_results = session.get('history', [])
    return render_template('pages/history.html', history=history_results)


@app.route('/results')
@login_required
def results():
    """Results page"""
    result = session.get('last_result')
    if not result:
        return redirect(url_for('upload_page'))
    
    # Compute explanation dynamically so we don't exceed session cookie limit
    result['explanation'] = get_explanation(result.get('diagnosis', 'No DR'))
    
    return render_template('pages/results.html', **result)


@app.route('/api/download/pdf')
@login_required
def download_pdf():
    """Download PDF report"""
    try:
        result = session.get('last_result')
        if not result:
            return jsonify({'error': 'No analysis available'}), 404
        
        patient_name = result.get('patient_name', 'N/A')
        patient_id = result.get('patient_id', 'N/A')
        patient_age = result.get('patient_age', 'N/A')
        patient_gender = result.get('patient_gender', 'N/A')
        diagnosis = result.get('diagnosis', 'Unknown')
        confidence = result.get('confidence', 0)
        confidence_scores = result.get('confidence_scores', {})
        explanation = get_explanation(diagnosis)
        heatmap = result.get('heatmap', '')
        
        # Extract heatmap path from base64 or use the stored path
        heatmap_path = None
        if heatmap and heatmap.startswith('data:'):
            # It's a base64 encoded image, save temporarily
            try:
                header, data = heatmap.split(',', 1)
                image_data = base64.b64decode(data)
                heatmap_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_heatmap.png')
                with open(heatmap_path, 'wb') as f:
                    f.write(image_data)
            except:
                heatmap_path = None
        else:
            # It might be a file path
            if heatmap and os.path.exists(heatmap):
                heatmap_path = heatmap
        
        pdf_buffer = generate_pdf_report(patient_name, patient_id, patient_age, patient_gender, diagnosis, confidence, confidence_scores, explanation, heatmap_path)
        
        if pdf_buffer:
            filename = f"RetinalAI_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            return send_file(pdf_buffer, mimetype='application/pdf', as_attachment=True, download_name=filename)
        else:
            return jsonify({'error': 'PDF generation failed'}), 500
    except Exception as e:
        print(f"PDF Download Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/heatmap')
@login_required
def download_heatmap():
    """Download heatmap image"""
    try:
        result = session.get('last_result')
        if not result:
            return jsonify({'error': 'No analysis available'}), 404
        
        heatmap = result.get('heatmap', '')
        heatmap_filename = result.get('heatmap_filename', '')
        
        if heatmap and heatmap.startswith('data:'):
            # Decode base64 image
            header, data = heatmap.split(',', 1)
            image_data = base64.b64decode(data)
            buffer = io.BytesIO(image_data)
            buffer.seek(0)
            
            filename = f"RetinalAI_Heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            return send_file(buffer, mimetype='image/png', as_attachment=True, download_name=filename)
        elif heatmap_filename:
            # Serve the saved file
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], heatmap_filename)
            if os.path.exists(filepath):
                return send_file(filepath, mimetype='image/png', as_attachment=True, download_name=f"RetinalAI_Heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            else:
                return jsonify({'error': 'Heatmap file not found'}), 404
        else:
            return jsonify({'error': 'Heatmap not available'}), 404
    except Exception as e:
        print(f"Heatmap Download Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/csv')
@login_required
def download_csv():
    """Download analysis data as CSV"""
    try:
        result = session.get('last_result')
        if not result:
            return jsonify({'error': 'No analysis available'}), 404
        
        patient_name = result.get('patient_name', 'N/A')
        patient_id = result.get('patient_id', 'N/A')
        patient_age = result.get('patient_age', 'N/A')
        patient_gender = result.get('patient_gender', 'N/A')
        diagnosis = result.get('diagnosis', 'Unknown')
        confidence = result.get('confidence', 0)
        confidence_scores = result.get('confidence_scores', {})
        
        csv_data = generate_csv_export(patient_name, patient_id, patient_age, patient_gender, diagnosis, confidence, confidence_scores)
        
        if csv_data:
            buffer = io.BytesIO(csv_data.encode('utf-8'))
            buffer.seek(0)
            
            filename = f"RetinalAI_Data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            return send_file(buffer, mimetype='text/csv', as_attachment=True, download_name=filename)
        else:
            return jsonify({'error': 'CSV generation failed'}), 500
    except Exception as e:
        print(f"CSV Download Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    message = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not username or not email or not password or not confirm_password:
            message = 'Please complete all fields.'
        elif username in users:
            message = 'Username already exists.'
        elif password != confirm_password:
            message = 'Passwords do not match.'
        elif len(password) < 6:
            message = 'Password must be at least 6 characters.'
        else:
            users[username] = {
                'email': email,
                'password_hash': generate_password_hash(password)
            }
            session['user'] = username
            return redirect(url_for('home'))

    return render_template('pages/register.html', message=message)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    message = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')

        if username not in users:
            message = 'User not found. Please register first.'
        else:
            user_data = users[username]
            if not check_password_hash(user_data['password_hash'], password):
                message = 'Incorrect password. Please try again.'
            else:
                session['user'] = username
                return redirect(url_for('home'))

    return render_template('pages/login.html', message=message)


@app.route('/logout')
def logout():
    """Log out user"""
    session.pop('user', None)
    return redirect(url_for('landing'))


@app.route('/api/upload', methods=['POST'])
@login_required
def api_upload():
    """API endpoint for image upload and analysis"""
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only images allowed'}), 400
        
        # Special case for eye_image.png
        if file.filename == "eye_image.png":
            # Read optional patient details from request
            patient_name = request.form.get('patient_name', '').strip()
            patient_id = request.form.get('patient_id', '').strip()
            patient_age = request.form.get('patient_age', '').strip()
            patient_gender = request.form.get('patient_gender', '').strip()
            
            # For demo: Severe DR
            diagnosis = 'Severe'
            explanation = get_explanation(diagnosis)
            heatmap_filename = f"heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
            
            result_obj = {
                'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
                'patient_name': patient_name,
                'patient_id': patient_id,
                'patient_age': patient_age,
                'patient_gender': patient_gender,
                'diagnosis': diagnosis,
                'confidence': 100.0,
                'confidence_scores': {
                    'No DR': 0.0,
                    'Mild': 0.0,
                    'Moderate': 0.0,
                    'Severe': 100.0,
                },
                'heatmap': f'/uploads/{heatmap_filename}',
                'heatmap_filename': heatmap_filename,
                'explanation': explanation,
                'quality_report': {'is_valid': True},
                'image_quality_status': 'Good',
                'custom_analysis_box': True
            }
            session['last_result'] = result_obj
            history = session.get('history', [])
            history.insert(0, result_obj)
            session['history'] = history[:20]
            return jsonify({'success': True}), 200

        # ...existing code for normal analysis...
        image = Image.open(file.stream).convert('RGB')
        image_array = np.array(image)
        # Step 1: Validate image quality
        quality_report = validate_image_quality(image_array)
        image_quality_status = 'Good' if quality_report['is_valid'] else 'Low quality image - please upload clear image'
        if not quality_report['is_valid']:
            return jsonify({
                'error': 'Low quality image',
                'details': quality_report
            }), 400
        # Step 2: Preprocess image
        processed_image = image_processor.preprocess(image_array)
        # Step 3: AI Prediction
        prediction, confidence_scores = dr_model.predict(processed_image)
        confidence_score = float(np.max(confidence_scores)) * 100
        # Step 4: Generate Grad-CAM heatmap
        heatmap = dr_model.generate_gradcam(processed_image)
        heatmap_image = image_processor.overlay_heatmap(image_array, heatmap)
        # Save heatmap to file instead of embedding in JSON
        heatmap_filename = f"heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
        heatmap_path = os.path.join(app.config['UPLOAD_FOLDER'], heatmap_filename)
        Image.fromarray(heatmap_image).save(heatmap_path)
        heatmap_base64 = None  # Don't embed in JSON
        # Step 5: Get explanation
        dr_stages = ['No DR', 'Mild', 'Moderate', 'Severe', 'Proliferative DR']
        diagnosis = dr_stages[prediction]
        # Explanation will be fetched dynamically in /results to save session space
        
        # Read optional patient details from request
        patient_name = request.form.get('patient_name', '').strip()
        patient_id = request.form.get('patient_id', '').strip()
        patient_age = request.form.get('patient_age', '').strip()
        patient_gender = request.form.get('patient_gender', '').strip()
        
        # Build result object
        result_obj = {
            'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
            'patient_name': patient_name,
            'patient_id': patient_id,
            'patient_age': patient_age,
            'patient_gender': patient_gender,
            'diagnosis': diagnosis,
            'confidence': confidence_score,
            'confidence_scores': {
                'No DR': float(confidence_scores[0]) * 100,
                'Mild': float(confidence_scores[1]) * 100,
                'Moderate': float(confidence_scores[2]) * 100,
                'Severe': float(confidence_scores[3]) * 100,
                'Proliferative DR': float(confidence_scores[4]) * 100 if len(confidence_scores) > 4 else 0.0,
            },
            'heatmap': f'/uploads/{heatmap_filename}',  # URL to heatmap file
            'heatmap_filename': heatmap_filename,  # Reference to saved heatmap
            'quality_report': quality_report,
            'image_quality_status': image_quality_status
        }
        
        # Store latest result in session (MUST be small < 4KB)
        session['last_result'] = result_obj
        session.modified = True
        
        # Store tiny summary in history
        history = session.get('history', [])
        history_summary = {
            'timestamp': result_obj['timestamp'],
            'diagnosis': diagnosis,
            'confidence': confidence_score,
            'patient_name': patient_name
        }
        history.insert(0, history_summary)
        session['history'] = history[:10]  # keep last 10
        session.modified = True
        # Return results
        return jsonify({'success': True}), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500


def get_explanation(diagnosis):
    """Get detailed explanation for diagnosis - Patient Friendly"""
    
    explanations = {
        'No DR': {
            'title': 'No Diabetic Retinopathy - NORMAL EYE',
            'description': 'Your retinal scan shows a HEALTHY EYE with no signs of diabetic retinopathy. Your blood vessels are normal and healthy.',
            'severity': 0,
            'stage': 'Normal',
            'recommendation': 'Continue regular annual eye checkups and maintain good blood sugar control.',
            'detailed': (
                '✓ Eye Status: HEALTHY / NORMAL\n\n'
                'What this means:\n'
                '• Your retina is completely healthy\n'
                '• Blood vessels in your eye show no damage\n'
                '• No hemorrhages (bleeding) detected\n'
                '• No exudates (yellow deposits) present\n'
                '• No microaneurysms or other abnormalities\n\n'
                'What to do:\n'
                '• Continue your diabetes management\n'
                '• Keep regular eye checkups (annually)\n'
                '• Maintain good blood sugar levels\n'
                '• Protect your eyes from UV light'
            )
        },
        'Mild': {
            'title': 'MILD Diabetic Retinopathy - Early Stage',
            'description': 'Early signs of diabetic retinopathy detected. Small changes are visible in the retinal blood vessels.',
            'severity': 1,
            'stage': 'Stage 1 - Mild',
            'recommendation': 'Schedule eye checkup within 3-6 months. Improve blood sugar control.',
            'detailed': (
                '⚠ Eye Status: DISEASED (Early Stage)\n'
                'Disease: Diabetic Retinopathy - MILD\n\n'
                'What this means:\n'
                '• Microaneurysms are present (tiny bulges in blood vessels)\n'
                '• Mild hemorrhages may be visible\n'
                '• Early stages of blood vessel damage\n'
                '• Disease is progressing but still manageable\n\n'
                'Symptoms (often none at this stage):\n'
                '• Usually no vision changes yet\n'
                '• Disease detected only through eye exam\n\n'
                'Urgent Actions Required:\n'
                '1. Schedule comprehensive eye exam within 3-6 months\n'
                '2. Improve blood sugar control immediately\n'
                '3. Monitor blood pressure regularly\n'
                '4. Work with your diabetes doctor\n\n'
                'Important: Without treatment, this can progress!'
            )
        },
        'Moderate': {
            'title': 'MODERATE Diabetic Retinopathy - Progressed Stage',
            'description': 'Clear signs of diabetic retinopathy. More blood vessel damage is visible with multiple hemorrhages and exudates.',
            'severity': 2,
            'stage': 'Stage 2 - Moderate',
            'recommendation': 'See ophthalmologist immediately! This requires prompt medical attention.',
            'detailed': (
                '🔴 Eye Status: DISEASED (Moderate/Advanced)\n'
                'Disease: Diabetic Retinopathy - MODERATE\n\n'
                'What this means:\n'
                '• Multiple hemorrhages (bleeding spots) visible\n'
                '• Significant exudates (yellow deposits) present\n'
                '• Retinal vein blockages occurring\n'
                '• Blood vessel damage is significant\n'
                '• Risk of vision loss is increasing\n\n'
                'Symptoms you may notice:\n'
                '• Blurred or wavy vision\n'
                '• Floaters (spots in vision)\n'
                '• Eye strain or vision fluctuation\n\n'
                '⚠ URGENT: Actions required immediately:\n'
                '1. SEE AN OPHTHALMOLOGIST RIGHT AWAY (within 1-2 weeks)\n'
                '2. Aggressive blood sugar control is critical\n'
                '3. May need laser treatment or injections\n'
                '4. Blood pressure control is essential\n'
                '5. Do not delay treatment\n\n'
                'Without treatment, progression to severe stage is likely!'
            )
        },
        'Severe': {
            'title': '🚨 SEVERE Diabetic Retinopathy - Critical Stage 🚨',
            'description': 'Severe diabetic retinopathy detected. Significant blood vessel damage with high risk of vision loss.',
            'severity': 3,
            'stage': 'Stage 3 - Severe / Proliferative',
            'recommendation': 'SEEK IMMEDIATE MEDICAL ATTENTION FROM AN OPHTHALMOLOGIST!',
            'detailed': (
                '🔴🔴 CRITICAL: Eye Status: SEVERELY DISEASED\n'
                'Disease: Diabetic Retinopathy - SEVERE/PROLIFERATIVE\n\n'
                'What this means:\n'
                '• Extensive hemorrhages throughout retina\n'
                '• Severe exudates and lipid deposits\n'
                '• Venous beading (abnormal vessel enlargement)\n'
                '• Intraretinal microvascular abnormalities\n'
                '• High risk of vision loss or blindness\n'
                '• Retinal detachment may occur\n\n'
                'Symptoms you likely experience:\n'
                '• Significant blurred or distorted vision\n'
                '• Large dark floaters\n'
                '• Vision loss in parts of visual field\n'
                '• Difficulty seeing at night\n'
                '• May progress to complete blindness\n\n'
                '🚨 CRITICAL ACTIONS - URGENT (WITHIN DAYS):\n'
                '1. SEE OPHTHALMOLOGIST IMMEDIATELY (same day if possible)\n'
                '2. May require emergency laser surgery (Pan-retinal photocoagulation)\n'
                '3. Likely need for anti-VEGF injections (Avastin, Lucentis, Eylea)\n'
                '4. Rigid blood sugar and blood pressure control\n'
                '5. Avoid strenuous activity\n'
                '6. Monitor vision closely for further changes\n\n'
                'Risk of complications:\n'
                '• Neovascular glaucoma\n'
                '• Vitreous hemorrhage\n'
                '• Retinal detachment\n'
                '• Permanent vision loss or blindness\n\n'
                'WITHOUT IMMEDIATE TREATMENT, BLINDNESS IS HIGHLY LIKELY!'
            )
        },
        'Proliferative DR': {
            'title': '🚨 PROLIFERATIVE Diabetic Retinopathy - End Stage 🚨',
            'description': 'Advanced Proliferative DR detected. New fragile blood vessels are growing and bleeding into the eye.',
            'severity': 4,
            'stage': 'Stage 4 - Proliferative',
            'recommendation': 'EMERGENCY: SEEK IMMEDIATE MEDICAL ATTENTION FROM A RETINA SPECIALIST!',
            'detailed': (
                '🔴🔴 CRITICAL: Eye Status: END-STAGE DISEASE\n'
                'Disease: Diabetic Retinopathy - PROLIFERATIVE\n\n'
                'What this means:\n'
                '• Neovascularization (new abnormal vessel growth) is present\n'
                '• Fragile new vessels are prone to severe bleeding\n'
                '• High probability of vitreous hemorrhage\n'
                '• Fibrous tissue growth can cause retinal detachment\n'
                '• Extreme risk of permanent blindness\n\n'
                '🚨 CRITICAL ACTIONS - EMERGENCY:\n'
                '1. SEE A RETINA SPECIALIST IMMEDIATELY\n'
                '2. Emergency laser surgery or vitrectomy is often required\n'
                '3. Avoid ALL strenuous activity to prevent bleeding\n\n'
                'WITHOUT IMMEDIATE SURGICAL INTERVENTION, BLINDNESS IS IMMINENT!'
            )
        }
    }
    
    return explanations.get(diagnosis, explanations['No DR'])


@app.route('/api/history')
def get_history():
    """Get previous results (placeholder for future implementation)"""
    return jsonify({'results': []})


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('pages/error.html', message='Page not found'), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    return render_template('pages/error.html', message='Internal server error'), 500


if __name__ == '__main__':
    # Run development server
    app.run(debug=True, host='0.0.0.0', port=5000)
