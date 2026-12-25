pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Install dependencies') {
            steps {
                sh 'python3 -m venv venv'
                sh 'venv/bin/pip install -r requirements.txt'
            }
        }
        stage('Test') {
    steps {
        sh 'PYTHONPATH=. python3 -m pytest tests/ -v'
    }
}
       
        stage('Build Docker image') {
            steps { sh 'docker build -t cloudguard:latest .' }
        }
    }
}
