// Optional reference pipeline. Requires a Jenkins agent with Git and Python 3.
// No production credentials, scheduling or writeback are configured in this repository.
// Enable a scheduler only after agreeing source-arrival and control SLAs.
pipeline {
    agent any
    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 5, unit: 'MINUTES')
        skipDefaultCheckout(true)
    }
    stages {
        stage('Fetch versioned snapshot') {
            steps {
                checkout scm
            }
        }
        stage('Reconcile and validate') {
            steps {
                // Preserve the complete control report; propagate validation failures.
                sh '''
                    mkdir -p artifacts
                    result=0
                    python3 scripts/validate_snapshot.py > artifacts/control-validation.txt 2>&1 || result=$?
                    cat artifacts/control-validation.txt
                    exit "$result"
                '''
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'artifacts/control-validation.txt', allowEmptyArchive: true
        }
    }
}
