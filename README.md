# JobRec
<img alt="gitleaks badge" src="https://img.shields.io/badge/protected%20by-gitleaks-blue">

The applicant-focused job board you didn't know you needed

# Accessing JobRec

JobRec is currently live at jobrec.thecoolsite.org, and it is automatically synced with the main branch of this repository.

Be aware that logging into the hosted JobRec instance will involve giving the JobRec team your email address, and if you use github/google SSO, we may get info about your accounts there as well.

If you want to try your hand at self-hosting this app, you will need to first get an openai API key and an auth0 application with an API audience. Then, you can use vite and python to run the frontend and backend. Refer to the .env.example file and aws deployment script to learn more. Since self-hosting isn't the goal of this application, we won't be providing any local installation scripts or further assistance.

## First Steps for Reviewers
1. Navigate to jobrec.thecoolsite.org
2. Log in or create an account
3. Upload your resume and start using the site

# Documentation
[Reference](doc/reference.md): system structure, APIs, configuration, database schemas, job sources, and listing pruning
[Tutorial](https://github.com/Work-At-JobRec/JobRec/blob/main/docs/tutorial.md)
[How To](https://github.com/Work-At-JobRec/JobRec/blob/main/docs/how-to.md)

# Known Issues
A few outstanding issues remain in the final deployed version:
* constraining job search by area is currently non-functional, but this feature is in development
*  A few UI modifications in response to user acceptance testing and course feedback remain unimplemented, but they are mostly nonfunctional
*  Though job recommendations are generally accurate, displayed compatibility scores are still low due to the algorithm used for job matching. This doesn't have an impact on the usefulness of recommendations, but it may lead users to believe they are less qualified for jobs than they truly are. 

# Contributors
- Luna Brown
- Luke McCartney
- Pranav Putta
- Sharvari Deshpande
