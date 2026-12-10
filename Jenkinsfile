
pipeline {
    agent any

    environment {
        APP_IMAGE = 'student-management-app'
        TEST_IMAGE = 'student-management-tests'
        NOTIFY_EMAIL = 'emanzaman2122@gmail.com'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                echo 'Source code fetched from GitHub'
            }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app python:3.12-slim \
                    sh -c "pip install flake8 && flake8 app.py --max-line-length=100 --extend-ignore=E501"
                '''
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app python:3.12-slim \
                    sh -c "pip install -r requirements.txt && python -m compileall -q app.py"
                '''
            }
        }

        stage('Docker Deployment') {
            steps {
                sh '''
                    docker compose up -d --build db app selenium
                    docker compose ps
                '''
            }
        }

        stage('Selenium Testing') {
            steps {
                sh '''
                    mkdir -p reports
                    docker compose build tests
                    docker compose run --build --rm tests
                '''
            }
        }

        stage('Publish Test Results') {
            steps {
                junit testResults: 'reports/report.xml',
                      allowEmptyResults: false
            }
        }
    }

    post {
        always {
            script {
                sh '''
                    mkdir -p reports

                    if [ ! -f reports/report.xml ]; then
                        echo '<?xml version="1.0" encoding="UTF-8"?>' > reports/report.xml
                        echo '<testsuites><testsuite name="Pipeline" tests="0" failures="0" errors="0"/></testsuites>' >> reports/report.xml
                    fi
                '''

                junit testResults: 'reports/report.xml',
                      allowEmptyResults: true

                archiveArtifacts artifacts: 'reports/report.xml',
                                 allowEmptyArchive: false

                emailext(
                    to: "${NOTIFY_EMAIL}",
                    subject: "Jenkins Build #${BUILD_NUMBER} - ${currentBuild.currentResult}",
                    body: """
                    Student Management System CI/CD Pipeline

                    Build Number: ${BUILD_NUMBER}
                    Pipeline Status: ${currentBuild.currentResult}
                    Jenkins Build URL: ${BUILD_URL}

                    Please find the Selenium JUnit test report attached.
                    """,
                    attachmentsPattern: 'reports/report.xml'
                )
            }
        }
    }
}
