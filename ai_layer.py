def analyze_resume_ai(resume_text):
    """
    Mock resume analyzer - returns fake but realistic data
    In production, this would call Claude
    """
    
    # Simulate skill extraction from resume text
    skills = []
    if 'python' in resume_text.lower():
        skills.append('Python')
    if 'javascript' in resume_text.lower():
        skills.append('JavaScript')
    if 'sql' in resume_text.lower():
        skills.append('SQL')
    if 'react' in resume_text.lower():
        skills.append('React')
    if 'machine learning' in resume_text.lower() or 'ml' in resume_text.lower():
        skills.append('Machine Learning')
    if 'backend' in resume_text.lower():
        skills.append('Backend Development')
    if 'frontend' in resume_text.lower():
        skills.append('Frontend Development')
    
    # Default skills if none found
    if not skills:
        skills = ['Python', 'Communication', 'Problem Solving']
    
    return {
        "skills": skills[:5],  # Return top 5
        "experience_level": "fresher",
        "interests": ["Backend Development", "AI/ML", "Startups"],
        "summary": f"Strong candidate with skills in {', '.join(skills[:3])}"
    }