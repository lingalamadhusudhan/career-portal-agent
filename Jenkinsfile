pipeline {

    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(
            numToKeepStr: '30',
            artifactNumToKeepStr: '15'
        ))
    }

    parameters {
        booleanParam(
            name: 'PUSH_DOCKER_IMAGE',
            defaultValue: false,
            description: 'Publish successful images to Docker Hub'
        )
    }

    environment {
        PROJECT_NAME = 'career-portal-agent'
        DOCKER_IMAGE = 'madhu58/career-portal-agent'

        TZ = 'Asia/Kolkata'

        PORTAL_URL = 'https://www.cloudflare.com/careers/'

        JOB_BOARD_URL = 'https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs'

        PATH = "/opt/homebrew/bin:/usr/local/bin:/Users/lingalamadhusudhanreddy/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:${env.PATH}"
    }

    stages {

        stage('1. Checkout Repository') {
            steps {
                deleteDir()
                checkout scm

                sh '''
                    pwd
                    git --version
                    git log -1 --oneline
                    ls -la
                '''
            }
        }

        stage('2. Verify Environment') {
            steps {
                sh '''
                    whoami
                    uname -m
                    echo "$PATH"

                    command -v docker
                    docker --version
                    docker compose version
                    docker info
                '''
            }
        }

        stage('3. Validate Project Files') {
            steps {
                sh '''
                    set -eu

                    for file in \
                        Dockerfile \
                        compose.yml \
                        docker/entrypoint.sh \
                        agent/config.py \
                        agent/requirements.txt \
                        agent/test_agent.py \
                        agent/validate_report.py \
                        docs/index.html \
                        docs/schedule_report.json
                    do
                        test -s "$file"
                        echo "[PASS] $file"
                    done

                    docker compose config --quiet
                '''
            }
        }

        stage('4. Build Testing Image') {
            steps {
                sh '''
                    docker build \
                        --target testing \
                        -t "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
                        .

                    docker image inspect \
                        "$DOCKER_IMAGE:build-$BUILD_NUMBER"
                '''
            }
        }

        stage('5. Validate Python Code') {
            steps {
                sh '''
                    docker run --rm \
                        --entrypoint python \
                        "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
                        --version

                    docker run --rm \
                        --entrypoint python \
                        "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
                        -m py_compile \
                        agent/config.py \
                        agent/test_agent.py \
                        agent/validate_report.py
                '''
            }
        }

        stage('6. Run Career Portal Agent') {
            steps {
                script {
                    env.AGENT_EXIT_CODE = sh(
                        returnStatus: true,
                        script: '''#!/bin/bash
set -eu
set -o pipefail

mkdir -p artifacts docs/reports
touch artifacts/agent-start

docker run --rm \
    --init \
    --shm-size=1g \
    --user "$(id -u):$(id -g)" \
    -e HOME=/tmp \
    -e TZ \
    -e PORTAL_URL \
    -e JOB_BOARD_URL \
    -v "$PWD/docs:/app/docs" \
    "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
    2>&1 | tee artifacts/agent-test.log
'''
                    ).toString()
                }
            }
        }

        stage('7. Validate JSON Reports') {
            steps {
                sh '''
                    set -eu

                    TODAY=$(TZ=Asia/Kolkata date +%F)

                    test -s docs/schedule_report.json
                    test -s "docs/reports/$TODAY.json"

                    test docs/schedule_report.json \
                        -nt artifacts/agent-start

                    test "docs/reports/$TODAY.json" \
                        -nt artifacts/agent-start

                    docker run --rm \
                        --user "$(id -u):$(id -g)" \
                        -e HOME=/tmp \
                        -e TZ \
                        -e PORTAL_URL \
                        -e JOB_BOARD_URL \
                        -v "$PWD/docs:/app/docs" \
                        "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
                        python agent/validate_report.py

                    cp docs/schedule_report.json \
                        artifacts/schedule-report.json

                    cp "docs/reports/$TODAY.json" \
                        artifacts/daily-report.json
                '''

                script {
                    if (env.AGENT_EXIT_CODE != '0') {
                        error('Career portal tests failed. Check archived reports.')
                    }
                }
            }
        }

        stage('8. Build Dashboard Image') {
            steps {
                sh '''
                    docker build \
                        --target dashboard \
                        -t "$DOCKER_IMAGE:dashboard-$BUILD_NUMBER" \
                        .
                '''
            }
        }

        stage('9. Test Dashboard Container') {
            steps {
                sh '''
                    set -eu

                    CONTAINER="career-jenkins-dashboard-$BUILD_NUMBER"

                    docker run -d \
                        --name "$CONTAINER" \
                        -p 127.0.0.1::8000 \
                        "$DOCKER_IMAGE:dashboard-$BUILD_NUMBER"

                    PORT=$(docker port "$CONTAINER" 8000/tcp \
                        | head -1 | awk -F: '{print $NF}')

                    URL="http://127.0.0.1:$PORT"

                    echo "Dashboard URL: $URL"

                    READY=0

                    for attempt in $(seq 1 30)
                    do
                        echo "Readiness attempt $attempt"

                        if curl -fsS \
                            --connect-timeout 2 \
                            --max-time 5 \
                            "$URL/" \
                            -o artifacts/dashboard-index.html
                        then
                            READY=1
                            break
                        fi

                        sleep 2
                    done

                    if [ "$READY" -ne 1 ]; then
                        docker logs "$CONTAINER" || true
                        exit 1
                    fi

                    test -s artifacts/dashboard-index.html

                    curl -fsS \
                        --retry 5 \
                        --retry-all-errors \
                        --max-time 15 \
                        "$URL/schedule_report.json" \
                        -o artifacts/dashboard-report.json

                    docker exec "$CONTAINER" \
                        python -m json.tool \
                        /app/docs/schedule_report.json \
                        > /dev/null

                    echo "Dashboard testing: PASS"
                '''
            }
        }

        stage('10. Publish Docker Hub Images') {

            when {
                expression {
                    return params.PUSH_DOCKER_IMAGE &&
                        sh(
                            script: 'git rev-parse HEAD | grep -Fx "$(git rev-parse origin/main)"',
                            returnStatus: true
                        ) == 0
                }
            }

            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'DockerHub-credentials',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        set -eu

                        printf '%s' "$DOCKERHUB_TOKEN" | \
                            docker login \
                            --username "$DOCKERHUB_USER" \
                            --password-stdin

                        trap 'docker logout >/dev/null 2>&1 || true' EXIT

                        docker tag \
                            "$DOCKER_IMAGE:build-$BUILD_NUMBER" \
                            "$DOCKER_IMAGE:latest"

                        docker tag \
                            "$DOCKER_IMAGE:dashboard-$BUILD_NUMBER" \
                            "$DOCKER_IMAGE:dashboard-latest"

                        docker push \
                            "$DOCKER_IMAGE:build-$BUILD_NUMBER"

                        docker push \
                            "$DOCKER_IMAGE:latest"

                        docker push \
                            "$DOCKER_IMAGE:dashboard-$BUILD_NUMBER"

                        docker push \
                            "$DOCKER_IMAGE:dashboard-latest"
                    '''
                }
            }
        }
    }

    post {

        always {

            archiveArtifacts(
                artifacts: 'artifacts/**/*,docs/reports/*.json,docs/schedule_report.json',
                allowEmptyArchive: true,
                fingerprint: true
            )

            sh '''
                if command -v docker >/dev/null 2>&1
                then
                    CONTAINER="career-jenkins-dashboard-$BUILD_NUMBER"

                    docker logs "$CONTAINER" || true
                    docker rm -f "$CONTAINER" || true
                fi
            '''
        }

        success {
            echo 'Career Portal Jenkins Pipeline: SUCCESS'
        }

        failure {
            echo 'Career Portal Jenkins Pipeline: FAILED'
            echo 'Review console output and archived reports.'
        }

        cleanup {
            echo 'Jenkins pipeline cleanup completed.'
        }
    }
}
