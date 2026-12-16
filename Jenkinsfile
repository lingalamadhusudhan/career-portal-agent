pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    triggers {
        // Daily at 09:00 AM IST = 03:30 UTC
        cron('30 3 * * *')
    }

    environment {
        TZ            = 'Asia/Kolkata'
        DOCKER_IMAGE  = 'madhu58/career-portal-agent'
        IMAGE_TAG     = "build-${env.BUILD_NUMBER}"
        PORTAL_URL    = 'https://www.cloudflare.com/careers/'
        JOB_BOARD_URL = 'https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs'
    }

    stages {
        stage('1. Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('2. Validate Source & JSON') {
            steps {
                sh '''
                    python3 -m py_compile agent/config.py agent/test_agent.py agent/validate_report.py
                    python3 -m json.tool docs/schedule_report.json > /dev/null
                '''
            }
        }

        stage('3. Build Docker Image') {
            steps {
                sh "docker build -t ${DOCKER_IMAGE}:${IMAGE_TAG} -t ${DOCKER_IMAGE}:latest ."
            }
        }

        stage('4. Execute Agent & Validate Reports') {
            steps {
                sh """
                    mkdir -p docs/reports
                    docker run --rm \
                      -e PORTAL_URL="${PORTAL_URL}" \
                      -e JOB_BOARD_URL="${JOB_BOARD_URL}" \
                      -e TZ="${TZ}" \
                      -v "\${WORKSPACE}/docs:/app/docs" \
                      ${DOCKER_IMAGE}:latest
                    python3 agent/validate_report.py
                """
            }
        }

        stage('5. Push Docker Image') {
            when {
                expression { env.BRANCH_NAME == 'main' || env.GIT_BRANCH == 'origin/main' }
            }
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push ${DOCKER_IMAGE}:${IMAGE_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                    '''
                }
            }
        }

        stage('6. Commit Daily JSON Reports') {
            when {
                expression { env.BRANCH_NAME == 'main' || env.GIT_BRANCH == 'origin/main' }
            }
            steps {
                withCredentials([string(credentialsId: 'github-pat', variable: 'GITHUB_TOKEN')]) {
                    sh '''
                        git config user.name "Jenkins CI Agent"
                        git config user.email "jenkins@local"
                        git add docs/schedule_report.json docs/reports/
                        git diff --cached --quiet || git commit -m "chore(qa): daily career portal report $(date -u +%Y-%m-%d)"
                        git push https://${GITHUB_TOKEN}@github.com/lingalamadhusudhan/career-portal-agent.git HEAD:main
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
        success {
            archiveArtifacts artifacts: 'docs/schedule_report.json,docs/reports/*.json', allowEmptyArchive: true
        }
    }
}