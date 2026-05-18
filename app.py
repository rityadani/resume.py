import streamlit as st
import openai
import json
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from docx import Document
import os

# Set page config
st.set_page_config(page_title="AI Resume Builder", page_icon="📄", layout="wide")

# Initialize session state
if 'resume_data' not in st.session_state:
    st.session_state.resume_data = {
        'personal_info': {},
        'education': [],
        'experience': [],
        'skills': [],
        'projects': [],
        'certifications': []
    }

def get_ai_suggestion(prompt, context):
    """Get AI suggestions for resume content"""
    try:
        client = openai.OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", ""))
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert resume writer and career coach. Provide helpful, concise suggestions to improve resumes."},
                {"role": "user", "content": f"{prompt}\n\nContext: {context}"}
            ],
            max_tokens=200,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI suggestion unavailable: {str(e)}"

def generate_pdf(resume_data, filename):
    """Generate PDF resume"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Personal Info
    personal = resume_data['personal_info']
    story.append(Paragraph(f"<b>{personal.get('name', 'Your Name')}</b>", styles['Heading1']))
    story.append(Paragraph(f"{personal.get('email', '')} | {personal.get('phone', '')} | {personal.get('location', '')}", styles['Normal']))
    story.append(Paragraph(personal.get('summary', ''), styles['Normal']))
    story.append(Spacer(1, 12))

    # Experience
    if resume_data['experience']:
        story.append(Paragraph("<b>Professional Experience</b>", styles['Heading2']))
        for exp in resume_data['experience']:
            story.append(Paragraph(f"<b>{exp.get('title', '')}</b> at {exp.get('company', '')}", styles['Normal']))
            story.append(Paragraph(f"{exp.get('start_date', '')} - {exp.get('end_date', '')}", styles['Normal']))
            story.append(Paragraph(exp.get('description', ''), styles['Normal']))
            story.append(Spacer(1, 6))

    # Education
    if resume_data['education']:
        story.append(Paragraph("<b>Education</b>", styles['Heading2']))
        for edu in resume_data['education']:
            story.append(Paragraph(f"<b>{edu.get('degree', '')}</b> in {edu.get('field', '')}", styles['Normal']))
            story.append(Paragraph(f"{edu.get('school', '')}, {edu.get('year', '')}", styles['Normal']))
            story.append(Spacer(1, 6))

    # Skills
    if resume_data['skills']:
        story.append(Paragraph("<b>Skills</b>", styles['Heading2']))
        skills_text = ", ".join(resume_data['skills'])
        story.append(Paragraph(skills_text, styles['Normal']))

    doc.build(story)

def main():
    st.title("🚀 Advanced AI Resume Builder")
    st.markdown("Build a professional resume with AI-powered suggestions and smart formatting.")

    # Sidebar for navigation
    page = st.sidebar.selectbox("Choose a section", ["Personal Info", "Experience", "Education", "Skills", "Projects", "AI Enhancements", "Export"])

    if page == "Personal Info":
        st.header("Personal Information")
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name", value=st.session_state.resume_data['personal_info'].get('name', ''))
            email = st.text_input("Email", value=st.session_state.resume_data['personal_info'].get('email', ''))
            phone = st.text_input("Phone", value=st.session_state.resume_data['personal_info'].get('phone', ''))

        with col2:
            location = st.text_input("Location", value=st.session_state.resume_data['personal_info'].get('location', ''))
            linkedin = st.text_input("LinkedIn URL", value=st.session_state.resume_data['personal_info'].get('linkedin', ''))
            website = st.text_input("Website/Portfolio", value=st.session_state.resume_data['personal_info'].get('website', ''))

        summary = st.text_area("Professional Summary", value=st.session_state.resume_data['personal_info'].get('summary', ''), height=100)

        if st.button("Save Personal Info"):
            st.session_state.resume_data['personal_info'] = {
                'name': name,
                'email': email,
                'phone': phone,
                'location': location,
                'linkedin': linkedin,
                'website': website,
                'summary': summary
            }
            st.success("Personal information saved!")

    elif page == "Experience":
        st.header("Work Experience")

        # Display existing experience
        for i, exp in enumerate(st.session_state.resume_data['experience']):
            with st.expander(f"Experience {i+1}: {exp.get('title', 'Untitled')}"):
                col1, col2 = st.columns(2)
                with col1:
                    exp['title'] = st.text_input(f"Job Title {i+1}", value=exp.get('title', ''), key=f"title_{i}")
                    exp['company'] = st.text_input(f"Company {i+1}", value=exp.get('company', ''), key=f"company_{i}")
                with col2:
                    exp['start_date'] = st.text_input(f"Start Date {i+1}", value=exp.get('start_date', ''), key=f"start_{i}")
                    exp['end_date'] = st.text_input(f"End Date {i+1}", value=exp.get('end_date', ''), key=f"end_{i}")
                exp['description'] = st.text_area(f"Description {i+1}", value=exp.get('description', ''), key=f"desc_{i}")

                if st.button(f"Get AI Suggestion for Experience {i+1}", key=f"ai_exp_{i}"):
                    suggestion = get_ai_suggestion(
                        "Improve this job description to be more impactful and use better action verbs:",
                        exp['description']
                    )
                    st.info(f"AI Suggestion: {suggestion}")

        # Add new experience
        st.subheader("Add New Experience")
        if st.button("Add Experience"):
            st.session_state.resume_data['experience'].append({
                'title': '',
                'company': '',
                'start_date': '',
                'end_date': '',
                'description': ''
            })
            st.rerun()

    elif page == "Education":
        st.header("Education")

        for i, edu in enumerate(st.session_state.resume_data['education']):
            with st.expander(f"Education {i+1}: {edu.get('degree', 'Untitled')}"):
                col1, col2 = st.columns(2)
                with col1:
                    edu['degree'] = st.text_input(f"Degree {i+1}", value=edu.get('degree', ''), key=f"degree_{i}")
                    edu['field'] = st.text_input(f"Field of Study {i+1}", value=edu.get('field', ''), key=f"field_{i}")
                with col2:
                    edu['school'] = st.text_input(f"School {i+1}", value=edu.get('school', ''), key=f"school_{i}")
                    edu['year'] = st.text_input(f"Graduation Year {i+1}", value=edu.get('year', ''), key=f"year_{i}")

        if st.button("Add Education"):
            st.session_state.resume_data['education'].append({
                'degree': '',
                'field': '',
                'school': '',
                'year': ''
            })
            st.rerun()

    elif page == "Skills":
        st.header("Skills & Technologies")

        skills_input = st.text_area("Enter your skills (one per line)", value='\n'.join(st.session_state.resume_data['skills']))
        st.session_state.resume_data['skills'] = [skill.strip() for skill in skills_input.split('\n') if skill.strip()]

        if st.button("Get AI Skill Suggestions"):
            current_skills = ', '.join(st.session_state.resume_data['skills'])
            suggestion = get_ai_suggestion(
                "Based on these skills, suggest 5-7 additional relevant skills that would complement them:",
                current_skills
            )
            st.info(f"AI Suggested Skills: {suggestion}")

    elif page == "AI Enhancements":
        st.header("AI-Powered Enhancements")

        if st.button("Optimize Professional Summary"):
            summary = st.session_state.resume_data['personal_info'].get('summary', '')
            if summary:
                optimized = get_ai_suggestion(
                    "Rewrite this professional summary to be more compelling and impactful:",
                    summary
                )
                st.session_state.resume_data['personal_info']['summary'] = optimized
                st.success("Summary optimized!")
                st.text_area("Optimized Summary", value=optimized, height=100)
            else:
                st.warning("Please add a professional summary first.")

        if st.button("Analyze Resume Strength"):
            resume_text = json.dumps(st.session_state.resume_data, indent=2)
            analysis = get_ai_suggestion(
                "Analyze this resume data and provide feedback on strengths, weaknesses, and suggestions for improvement:",
                resume_text
            )
            st.subheader("AI Resume Analysis")
            st.write(analysis)

    elif page == "Export":
        st.header("Export Your Resume")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Generate PDF"):
                filename = f"{st.session_state.resume_data['personal_info'].get('name', 'resume').replace(' ', '_')}.pdf"
                generate_pdf(st.session_state.resume_data, filename)
                st.success(f"PDF generated: {filename}")

                with open(filename, "rb") as f:
                    st.download_button(
                        label="Download PDF",
                        data=f,
                        file_name=filename,
                        mime="application/pdf"
                    )

        with col2:
            if st.button("Generate Word Document"):
                doc = Document()
                doc.add_heading(st.session_state.resume_data['personal_info'].get('name', 'Your Name'), 0)

                # Add content to Word doc
                doc.add_paragraph(st.session_state.resume_data['personal_info'].get('summary', ''))

                if st.session_state.resume_data['experience']:
                    doc.add_heading('Professional Experience', level=1)
                    for exp in st.session_state.resume_data['experience']:
                        doc.add_paragraph(f"{exp.get('title', '')} at {exp.get('company', '')}", style='List Bullet')
                        doc.add_paragraph(f"{exp.get('start_date', '')} - {exp.get('end_date', '')}")
                        doc.add_paragraph(exp.get('description', ''))

                filename = f"{st.session_state.resume_data['personal_info'].get('name', 'resume').replace(' ', '_')}.docx"
                doc.save(filename)
                st.success(f"Word document generated: {filename}")

                with open(filename, "rb") as f:
                    st.download_button(
                        label="Download Word Document",
                        data=f,
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )

    # Display current resume data
    with st.sidebar:
        st.subheader("Resume Preview")
        if st.session_state.resume_data['personal_info'].get('name'):
            st.write(f"**Name:** {st.session_state.resume_data['personal_info']['name']}")
        st.write(f"**Experience:** {len(st.session_state.resume_data['experience'])} entries")
        st.write(f"**Education:** {len(st.session_state.resume_data['education'])} entries")
        st.write(f"**Skills:** {len(st.session_state.resume_data['skills'])} skills")

if __name__ == "__main__":
    main()