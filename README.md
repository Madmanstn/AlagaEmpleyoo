
# AlagaEmpleyoo

AlagaEmpleyo: An AI-Assisted Human Resources Care, Performance, and Project Assignment System is developed to address these operational challenges. The system serves as a web-based platform that integrates essential human resource functions, including workforce profile management, attendance tracking, performance evaluation, and project assignment. Through the automation of these processes, the system improves data accuracy, minimizes administrative workload, and enhances overall organizational efficiency.


steps to run this project locally after cloning.

1. Clone the repository
bash
git clone https://github.com/Madmanstn/AlagaEmpleyoo.git
cd AlagaEmpleyoo
2. Create and activate a virtual environment

Windows (PowerShell):

bash
python -m venv venv
venv\Scripts\Activate.ps1

macOS / Linux:

bash
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Set up environment variables

Create a .env file in the project root (same folder as manage.py) with the following:

SECRET_KEY=your-django-secret-key-here
GROQ_API_KEY=your-groq-api-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

Never commit your .env file. It's already excluded via .gitignore. You can generate a new Django secret key at https://djecrety.ir/ if needed. Get a free Groq API key at https://console.groq.com/

5. Run database migrations
bash
python manage.py migrate
6. Create a superuser (admin account)
bash
python manage.py createsuperuser
7. Run the development server
bash
python manage.py runserver