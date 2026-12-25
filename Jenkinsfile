def runCmd(String unixCmd, String winCmd = '') {
    if (isUnix()) {
        sh unixCmd
    } else {
        bat winCmd ? winCmd : unixCmd
    }
}

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 45, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        REPO_URL          = 'https://github.com/lingalamadhusudhan/career-portal-agent.git'
        DOCKER_CRED_ID    = 'dockerhub-creds'
        DOCKER_USER       = 'vikasgajjela'
        TEST_IMAGE        = "${DOCKER_USER}/career-portal-agent-test"
        DASHBOARD_IMAGE   = "${DOCKER_USER}/career-portal-dashboard"
        IMAGE_TAG         = "${BUILD_NUMBER}"
        TEST_CONTAINER    = "career-portal-dash-test-${BUILD_NUMBER}"
        LIVE_CONTAINER    = "career-portal-dashboard-live"
        LIVE_URL          = 'http://localhost:8000'
        REPORTS_DIR       = 'docs/reports'
    }

    stages {
        stage('1. Checkout Repository') {
            steps {
                deleteDir()
                checkout([
                    $class: 'GitSCM',
                    branches: [[name: '*/main']],
                    userRemoteConfigs: [[
                        url: "${REPO_URL}"
                    ]]
                ])
                runCmd('git log -1 --oneline', 'git log -1 --oneline')
            }
        }

        stage('2. Verify Environment') {
            steps {
                runCmd(
                    '''
                    set -e
                    echo "Running on Unix-like OS"
                    git --version
                    docker --version
                    docker info > /dev/null
                    if command -v python3 >/dev/null 2>&1; then
                        python3 --version
                    elif command -v python >/dev/null 2>&1; then
                        python --version
                    else
                        echo "WARN: Host Python not found; continuing with Docker."
                    fi
                    ''',
                    '''
                    @echo off
                    echo Running on Windows
                    git --version || exit /b 1
                    docker --version || exit /b 1
                    docker info >nul || exit /b 1

                    where python >nul 2>&1
                    if %errorlevel% equ 0 (
                        python --version
                        exit /b 0
                    )

                    where py >nul 2>&1
                    if %errorlevel% equ 0 (
                        py -3 --version
                        exit /b 0
                    )

                    echo WARN: Host Python/py not found on Windows PATH; continuing with Docker.
                    exit /b 0
                    '''
                )
            }
        }

        stage('3. Validate Project Files') {
            steps {
                runCmd(
                    '''
                    ls -la
                    test -f Dockerfile || (echo "Missing Dockerfile" && exit 1)
                    test -f agent/requirements.txt || (echo "Missing agent/requirements.txt" && exit 1)
                    test -f agent/test_agent.py || (echo "Missing agent/test_agent.py" && exit 1)
                    ''',
                    '''
                    dir
                    if not exist "Dockerfile" (echo Missing Dockerfile & exit /b 1)
                    if not exist "agent\\requirements.txt" (echo Missing agent\\requirements.txt & exit /b 1)
                    if not exist "agent\\test_agent.py" (echo Missing agent\\test_agent.py & exit /b 1)
                    '''
                )
            }
        }

        stage('4. Build Testing Image') {
            steps {
                runCmd(
                    """docker build --target testing -t "${TEST_IMAGE}:${IMAGE_TAG}" -t "${TEST_IMAGE}:latest" .""",
                    """docker build --target testing -t "${TEST_IMAGE}:${IMAGE_TAG}" -t "${TEST_IMAGE}:latest" ."""
                )
            }
        }

        stage('5. Validate Python Code') {
            steps {
                runCmd(
                    """docker run --rm "${TEST_IMAGE}:${IMAGE_TAG}" python -m compileall -q agent""",
                    """docker run --rm "${TEST_IMAGE}:${IMAGE_TAG}" python -m compileall -q agent"""
                )
            }
        }

        stage('6. Run Career Portal Agent') {
            steps {
                runCmd(
                    """
                    mkdir -p "${REPORTS_DIR}"
                    docker run --rm --user 0 --shm-size=1g -v "${WORKSPACE}/docs:/app/docs" "${TEST_IMAGE}:${IMAGE_TAG}"
                    """,
                    '''
                    @echo off
                    if exist "docs_stage" rmdir /s /q "docs_stage"
                    if not exist "docs" mkdir "docs"
                    xcopy /E /I /Q /Y "docs" "docs_stage" >nul
                    if not exist "docs_stage\\reports" mkdir "docs_stage\\reports"
                    docker run --rm --user 0 --shm-size=1g -v "%WORKSPACE%\\docs_stage:/app/docs" "%TEST_IMAGE%:%IMAGE_TAG%"
                    if errorlevel 1 exit /b 1
                    if not exist "docs\\reports" mkdir "docs\\reports"
                    if exist "docs\\schedule_report.json" attrib -R -S -H "docs\\schedule_report.json" >nul 2>&1
                    if exist "docs\\schedule_report.json" del /F /Q "docs\\schedule_report.json" >nul 2>&1
                    if exist "docs_stage\\schedule_report.json" copy /Y "docs_stage\\schedule_report.json" "docs\\schedule_report.json" >nul
                    if exist "docs_stage\\reports" xcopy /E /I /Q /Y "docs_stage\\reports" "docs\\reports" >nul
                    rmdir /s /q "docs_stage"
                    '''
                )
            }
        }

        stage('7. Validate JSON Reports') {
            steps {
                runCmd(
                    """
                    docker run --rm --user 0 -w /app -v "${WORKSPACE}/docs:/app/docs" "${TEST_IMAGE}:${IMAGE_TAG}" python -c "import glob, json, sys; files=sorted(glob.glob('docs/reports/*.json')); print('Found JSON files:', files); sys.exit(1) if not files else None; [json.load(open(f, encoding='utf-8')) for f in files]; print('All JSON reports valid.')"
                    """,
                    """
                    docker run --rm --user 0 -w /app -v "%WORKSPACE%\\docs:/app/docs" "${TEST_IMAGE}:${IMAGE_TAG}" python -c "import glob, json, sys; files=sorted(glob.glob('docs/reports/*.json')); print('Found JSON files:', files); sys.exit(1) if not files else None; [json.load(open(f, encoding='utf-8')) for f in files]; print('All JSON reports valid.')"
                    """
                )
            }
        }

        stage('8. Build Dashboard Image') {
            steps {
                runCmd(
                    '''
                    if [ -f Dockerfile.dashboard ]; then
                        docker build -f Dockerfile.dashboard -t "${DASHBOARD_IMAGE}:${IMAGE_TAG}" -t "${DASHBOARD_IMAGE}:latest" .
                    else
                        docker build --target dashboard -t "${DASHBOARD_IMAGE}:${IMAGE_TAG}" -t "${DASHBOARD_IMAGE}:latest" .
                    fi
                    ''',
                    '''
                    if exist "Dockerfile.dashboard" (
                        docker build -f Dockerfile.dashboard -t "%DASHBOARD_IMAGE%:%IMAGE_TAG%" -t "%DASHBOARD_IMAGE%:latest" .
                    ) else (
                        docker build --target dashboard -t "%DASHBOARD_IMAGE%:%IMAGE_TAG%" -t "%DASHBOARD_IMAGE%:latest" .
                    )
                    '''
                )
            }
        }

        stage('9. Test Dashboard Container') {
            steps {
                runCmd(
                    '''
                    if docker image inspect "${DASHBOARD_IMAGE}:${IMAGE_TAG}" > /dev/null 2>&1; then
                        docker rm -f "${TEST_CONTAINER}" >/dev/null 2>&1 || true
                        docker run -d --name "${TEST_CONTAINER}" -P "${DASHBOARD_IMAGE}:${IMAGE_TAG}"
                        sleep 5
                        docker ps --filter "name=${TEST_CONTAINER}"
                        docker port "${TEST_CONTAINER}" || true
                        docker logs "${TEST_CONTAINER}" || true
                    else
                        echo "Dashboard image not built, skipping container smoke test."
                    fi
                    ''',
                    '''
                    docker inspect "%DASHBOARD_IMAGE%:%IMAGE_TAG%" >nul 2>&1
                    if errorlevel 1 (
                        echo Dashboard image not built, skipping container smoke test.
                    ) else (
                        docker rm -f "%TEST_CONTAINER%" >nul 2>&1
                        docker run -d --name "%TEST_CONTAINER%" -P "%DASHBOARD_IMAGE%:%IMAGE_TAG%"
                        timeout /t 5 /nobreak >nul
                        docker ps --filter "name=%TEST_CONTAINER%"
                        docker port "%TEST_CONTAINER%"
                        docker logs "%TEST_CONTAINER%"
                    )
                    '''
                )
            }
        }

        stage('10. Publish Docker Hub Images') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: "${DOCKER_CRED_ID}",
                    usernameVariable: 'DOCKER_USERNAME',
                    passwordVariable: 'DOCKER_PASSWORD'
                )]) {
                    runCmd(
                        '''
                        set -e
                        printf '%s' "$DOCKER_PASSWORD" | docker login -u "$DOCKER_USERNAME" --password-stdin
                        docker push "${TEST_IMAGE}:${IMAGE_TAG}"
                        docker push "${TEST_IMAGE}:latest"
                        if docker image inspect "${DASHBOARD_IMAGE}:${IMAGE_TAG}" > /dev/null 2>&1; then
                            docker push "${DASHBOARD_IMAGE}:${IMAGE_TAG}"
                            docker push "${DASHBOARD_IMAGE}:latest"
                        fi
                        docker logout
                        ''',
                        '''
                        powershell -NoProfile -Command "$env:DOCKER_PASSWORD | docker login -u $env:DOCKER_USERNAME --password-stdin"
                        if errorlevel 1 exit /b 1
                        docker push "%TEST_IMAGE%:%IMAGE_TAG%"
                        if errorlevel 1 exit /b 1
                        docker push "%TEST_IMAGE%:latest"
                        if errorlevel 1 exit /b 1
                        docker inspect "%DASHBOARD_IMAGE%:%IMAGE_TAG%" >nul 2>&1
                        if not errorlevel 1 (
                            docker push "%DASHBOARD_IMAGE%:%IMAGE_TAG%"
                            if errorlevel 1 exit /b 1
                            docker push "%DASHBOARD_IMAGE%:latest"
                            if errorlevel 1 exit /b 1
                        )
                        docker logout
                        '''
                    )
                }
            }
        }

        stage('11. Deploy & Open Live Page') {
            steps {
                runCmd(
                    '''
                    docker rm -f "${LIVE_CONTAINER}" >/dev/null 2>&1 || true
                    docker run -d --name "${LIVE_CONTAINER}" -p 8000:8000 "${DASHBOARD_IMAGE}:latest"
                    echo "Waiting for live dashboard at ${LIVE_URL}..."
                    for i in $(seq 1 12); do
                        if curl -fsSL "${LIVE_URL}/schedule_report.json" >/dev/null 2>&1; then
                            echo "Live dashboard is up: ${LIVE_URL}"
                            break
                        fi
                        sleep 2
                    done
                    /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "Start-Process '${LIVE_URL}'" || true
                    ''',
                    '''
                    docker rm -f "%LIVE_CONTAINER%" >nul 2>&1 || ver >nul
                    docker run -d --name "%LIVE_CONTAINER%" -p 8000:8000 "%DASHBOARD_IMAGE%:latest"
                    timeout /t 4 /nobreak >nul
                    powershell -NoProfile -Command "Start-Process '%LIVE_URL%'"
                    '''
                )
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: "${REPORTS_DIR}/**/*.json", allowEmptyArchive: true
            runCmd(
                '''
                docker rm -f "${TEST_CONTAINER}" 2>/dev/null || true
                rm -rf docs_stage
                ''',
                '''
                docker rm -f "%TEST_CONTAINER%" >nul 2>&1 || ver >nul
                if exist "docs_stage" rmdir /s /q "docs_stage" >nul 2>&1
                '''
            )
            echo 'Jenkins pipeline cleanup completed.'
        }
        success {
            echo "Career Portal Jenkins Pipeline: SUCCESS — Live page: ${LIVE_URL}"
        }
        failure {
            echo 'Career Portal Jenkins Pipeline: FAILED'
            echo 'Review console output and archived reports.'
        }
    }
}