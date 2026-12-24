pipeline {
  agent any

  options {
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
    timestamps()
  }

  environment {
    DOCKERHUB_USER = 'srinutechguru'
    IMAGE_NAME     = "${DOCKERHUB_USER}/p10-mlops-diabetes-api"
    IMAGE_TAG      = "v1.0.${BUILD_NUMBER}"
    GIT_REPO       = 'https://github.com/srinutechguru/p10-mlops-fastapi-diabetes-api.git'
    SLACK_CHANNEL  = '#srinutechguru-cicd'
  }

  stages {
    stage('1. Checkout') {
      steps {
        git branch: 'main', url: "${GIT_REPO}"
      }
    }

    stage('2. Python Syntax Check') {
      steps {
        sh 'python3 -m py_compile app/train.py app/main.py'
      }
    }

    stage('3. Build Docker Image (Train Model in Stage 1)') {
      steps {
        sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ./app"
      }
    }

    stage('4. Smoke Test (/health + /predict)') {
      steps {
        sh """
          docker run -d --name p10-smoke-${BUILD_NUMBER} -p 8000:8000 ${IMAGE_NAME}:${IMAGE_TAG}
          sleep 6
          curl -sf http://localhost:8000/health
          curl -sf -X POST http://localhost:8000/predict \
            -H "Content-Type: application/json" \
            -d '{"Pregnancies":2,"Glucose":130,"BloodPressure":70,"BMI":28.5,"Age":45}'
          docker rm -f p10-smoke-${BUILD_NUMBER}
        """
      }
    }

    stage('5. Trivy Security Scan') {
      steps {
        sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${IMAGE_NAME}:${IMAGE_TAG}"
      }
    }

    stage('6. Push to Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
          sh 'echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin'
          sh "docker push ${IMAGE_NAME}:${IMAGE_TAG} && docker push ${IMAGE_NAME}:latest"
        }
      }
    }

    stage('7. Deploy to dev') {
      steps {
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-dev --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/dev && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/dev'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-dev --timeout=120s'
        }
      }
    }

    stage('8. Promote to qa') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to QA (p10-qa)?", ok: 'Promote to QA'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-qa --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/qa && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/qa'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-qa --timeout=120s'
        }
      }
    }

    stage('9. Promote to perf') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PERF (p10-perf)?", ok: 'Promote to PERF'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-perf --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/perf && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/perf'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-perf --timeout=120s'
        }
      }
    }

    stage('10. Promote to uat') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to UAT (p10-uat)?", ok: 'Promote to UAT'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-uat --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/uat && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/uat'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-uat --timeout=120s'
        }
      }
    }

    stage('11. Promote to pre-prod') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PRE-PROD (p10-pre-prod)?", ok: 'Promote to PRE-PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-pre-prod --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/pre-prod && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/pre-prod'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-pre-prod --timeout=120s'
        }
      }
    }

    stage('12. Promote to prod') {
      steps {
        input message: "Approve FINAL promotion of ${IMAGE_TAG} to PROD (p10-prod)?", ok: 'Deploy PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p10-prod --dry-run=client -o yaml | kubectl apply -f -'
          sh "cd k8s/overlays/prod && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/prod'
          sh 'kubectl rollout status deployment/diabetes-api -n p10-prod --timeout=120s'
        }
      }
    }
  }

  post {
    success {
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"✅ [SUCCESS] p10-mlops-diabetes-api ${IMAGE_TAG} pipeline completed (#${BUILD_NUMBER})"}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    failure {
      sh "docker rm -f p10-smoke-${BUILD_NUMBER} || true"
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"🚨 [FAILED] p10-mlops-diabetes-api ${IMAGE_TAG} failed at build #${BUILD_NUMBER} — check Jenkins logs."}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    always {
      cleanWs()
    }
  }
}
