pipeline {
    agent { label 'sp23-bcs-015-linux' }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        REPORT_RECEIVER_URL = 'http://host.docker.internal:5001/report'
        VENV_DIR = '.venv'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Environment Check') {
            steps {
                echo "Job Name: ${env.JOB_NAME}"
                echo "Build Number: ${env.BUILD_NUMBER}"
                echo "Agent Name: ${env.NODE_NAME}"
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv "$VENV_DIR"
                    "$VENV_DIR/bin/python" -m pip install --upgrade pip
                    "$VENV_DIR/bin/pip" install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '"$VENV_DIR/bin/pytest" -v --junitxml=junit.xml'
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '"$VENV_DIR/bin/python" build_report.py junit.xml report.json'
                sh 'cat report.json'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'junit.xml, report.json', fingerprint: true
                junit testResults: 'junit.xml', allowEmptyResults: false
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    curl --fail --silent --show-error \\
                        -X POST "$REPORT_RECEIVER_URL" \\
                        -H 'Content-Type: application/json' \\
                        --data-binary @report.json
                '''
            }
        }
    }

    post {
        always {
            script {
                if (fileExists('report.json')) {
                    archiveArtifacts artifacts: 'junit.xml, report.json', allowEmptyArchive: true, fingerprint: true
                    sh '''
                        curl --fail --silent --show-error \\
                            -X POST "$REPORT_RECEIVER_URL" \\
                            -H 'Content-Type: application/json' \\
                            --data-binary @report.json
                    '''
                }
            }
        }
        failure { echo 'Build FAILED; report generation and delivery were attempted.' }
        success { echo 'Build PASSED.' }
    }
}
