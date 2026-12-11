pipeline {
  agent any
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install dependencies') {
      steps { sh 'python3 -m pip install -r requirements.txt' }
    }
    stage('Automated tests') {
      steps { sh 'python3 -m pytest -q' }
    }
    stage('Build Docker image') {
      steps { sh 'docker build -t student-management:${BUILD_NUMBER} .' }
    }
    stage('Deploy locally') {
      when { branch 'main' }
      steps {
        sh 'docker rm -f student-app || true'
        sh 'docker run -d --name student-app --restart unless-stopped -p 5000:5000 student-management:${BUILD_NUMBER}'
      }
    }
  }
  post {
    success { echo 'Pipeline completed successfully.' }
    failure { echo 'Pipeline failed. Check stage logs.' }
  }
}
