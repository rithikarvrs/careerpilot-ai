from pypdf import PdfReader
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import shutil
import os
import smtplib
from email.mime.text import MIMEText
from twilio.rest import Client
from ai_layer import analyze_resume_ai

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)

# Email details
SENDER_EMAIL = "rithikaramalingam7@gmail.com"
APP_PASSWORD = "fhvrsqrwtnggaexf"

# Twilio details
TWILIO_SID = "AC2006fb1dc67b346f419f101f779643a1"
TWILIO_AUTH_TOKEN = "dcd2583db2f936e7773497ba22b2974c"
TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"

# Pydantic Models
class WhatsAppRequest(BaseModel):
    to_number: str
    message: str

class EmailRequest(BaseModel):
    to_email: str
    subject: str
    body: str

@app.get("/")
def home():
    return {"message": "CareerPilot backend is running"}

# Route 1: Upload a resume file + call AI layer
@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    # Save the file
    save_path = f"uploads/{file.filename}"
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Extract text from file
    resume_text = ""
    
    # Try to read as PDF first
    if file.filename.lower().endswith('.pdf'):
        try:
            from pypdf import PdfReader
            pdf_reader = PdfReader(save_path)
            for page in pdf_reader.pages:
                resume_text += page.extract_text()
        except:
            resume_text = f"Resume file: {file.filename} (PDF extraction failed, but file received)"
    else:
        # For text files, read as plain text
        try:
            with open(save_path, 'r', encoding='utf-8') as f:
                resume_text = f.read()
        except:
            resume_text = f"Resume file: {file.filename} (Text extraction failed)"
    
    # Call AI layer to analyze resume
    ai_result = analyze_resume_ai(resume_text)
    
    # Match to opportunities
    matching_opportunities = get_opportunities()["opportunities"]
    
    return {
        "message": "Resume uploaded and analyzed successfully",
        "filename": file.filename,
        "extracted_skills": ai_result,
        "matched_opportunities": matching_opportunities[:5]
    }

# Route 2: Get seeded opportunities
@app.get("/opportunities")
def get_opportunities():
    opportunities = [
        # Internships
        {"title": "Backend Engineer Intern", "company": "Flipkart", "type": "internship", "duration": "6 months", "stipend": "₹50,000/month"},
        {"title": "Frontend Developer Intern", "company": "Amazon", "type": "internship", "duration": "3 months", "stipend": "₹45,000/month"},
        {"title": "Data Science Intern", "company": "Microsoft", "type": "internship", "duration": "6 months", "stipend": "₹60,000/month"},
        {"title": "AI/ML Intern", "company": "Google", "type": "internship", "duration": "3-6 months", "stipend": "₹70,000/month"},
        {"title": "Full Stack Intern", "company": "Swiggy", "type": "internship", "duration": "6 months", "stipend": "₹40,000/month"},
        
        # Jobs
        {"title": "Software Developer (Graduate Program)", "company": "TCS", "type": "job", "package": "₹3.6 LPA"},
        {"title": "Junior Software Engineer", "company": "Infosys", "type": "job", "package": "₹3.5 LPA"},
        {"title": "Associate Software Engineer", "company": "Tech Mahindra", "type": "job", "package": "₹4.0 LPA"},
        {"title": "Software Engineer", "company": "Accenture", "type": "job", "package": "₹4.5 LPA"},
        {"title": "Backend Developer", "company": "OYO Rooms", "type": "job", "package": "₹12 LPA"},
        {"title": "Full Stack Engineer", "company": "Razorpay", "type": "job", "package": "₹15 LPA"},
        {"title": "Python Developer", "company": "Dream11", "type": "job", "package": "₹13 LPA"},
        {"title": "Data Engineer", "company": "Walmart (PhonePe)", "type": "job", "package": "₹16 LPA"},
        
        # Hackathons
        {"title": "HackWithInfy 2026", "company": "Infosys", "type": "hackathon", "prize": "₹2,00,000", "mode": "online"},
        {"title": "Smart India Hackathon 2026", "company": "Govt of India", "type": "hackathon", "prize": "₹1,00,000", "mode": "offline"},
        {"title": "TechGeek Hackathon", "company": "HackerEarth", "type": "hackathon", "prize": "₹50,000", "mode": "online"},
        {"title": "AI Innovation Challenge", "company": "Microsoft", "type": "hackathon", "prize": "AWS credits", "mode": "online"},
    ]
    return {"opportunities": opportunities}

# Route 3: Track application status
@app.post("/track-status")
def track_status(opportunity_title: str, status: str):
    return {"opportunity": opportunity_title, "status": status, "tracked": True}

# Route 4: Send WhatsApp notification
@app.post("/send-whatsapp")
def send_whatsapp(request: WhatsAppRequest):
    client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)
    sent_message = client.messages.create(
        from_=TWILIO_WHATSAPP_NUMBER,
        body=request.message,
        to=f"whatsapp:{request.to_number}"
    )
    return {"message": "WhatsApp sent successfully", "sid": sent_message.sid}

# Route 5: Send Email notification
@app.post("/send-email")
def send_email(request: EmailRequest):
    msg = MIMEText(request.body)
    msg['Subject'] = request.subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = request.to_email
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)
    return {"message": "Email sent successfully", "to": request.to_email}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)