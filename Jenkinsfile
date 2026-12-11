pipeline {
  agent any
  options {
    timestamps()
    disableConcurrentBuilds()
  }
  stages {
    stage('Checkout') {
      steps { checkout scm }
    }
    stage('Install dependencies') {
      steps {
        sh 'python3 -m pip install --disable-pip-version-check -r requirements.txt'
      }
    }
    stage('Automated tests') {
      steps {
        sh 'python3 -m pytest -q --junitxml=test-results.xml'
      }
      post {
        always {
          junit allowEmptyResults: false, testResults: 'test-results.xml'
        }
      }
    }
    stage('Application smoke test') {
      steps {
        sh '''
          DATABASE_PATH=/tmp/student-management-${BUILD_NUMBER}.db \
          python3 app/app.py >/tmp/student-management-${BUILD_NUMBER}.log 2>&1 &
          pid=$!
          trap 'kill $pid 2>/dev/null || true' EXIT
          for i in $(seq 1 20); do
            if curl -fsS http://127.0.0.1:5000/health >/dev/null; then exit 0; fi
            sleep 1
          done
          cat /tmp/student-management-${BUILD_NUMBER}.log
          exit 1
        '''
      }
    }
    stage('Build Docker image') {
      steps {
        sh 'docker build -t student-management:${BUILD_NUMBER} -t student-management:latest .'
      }
    }
    stage('Deploy locally') {
      when { branch 'main' }
      steps {
        sh '''
          docker rm -f student-app || true
          docker run -d --name student-app --restart unless-stopped \
            -p 5000:5000 \
            -v student-management-data:/app/data \
            student-management:${BUILD_NUMBER}
          for i in $(seq 1 20); do
            if curl -fsS http://127.0.0.1:5000/health >/dev/null; then exit 0; fi
            sleep 1
          done
          docker logs student-app
          exit 1
        '''
      }
    }
  }
  post {
    success { echo 'Pipeline completed successfully.' }
    failure { echo 'Pipeline failed. Check stage logs.' }
  }
}
