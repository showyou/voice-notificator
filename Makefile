# Bus Guide Kubernetes Deployment Makefile

# Configuration
REGISTRY ?= asia-northeast1-docker.pkg.dev/custom-sun-238300/bus-navi-app
VERSION ?= latest
BACKEND_IMAGE = $(REGISTRY)/browser-tts-backend
FRONTEND_IMAGE = $(REGISTRY)/browser-tts-frontend

# Colors
GREEN  := $(shell tput -Txterm setaf 2)
YELLOW := $(shell tput -Txterm setaf 3)
RESET  := $(shell tput -Txterm sgr0)

.PHONY: help
help: ## Show this help message
	@echo "$(GREEN)Bus Guide Kubernetes Deployment$(RESET)"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(RESET) %s\n", $$1, $$2}'
	@echo ""
	@echo "Environment variables:"
	@echo "  REGISTRY=$(REGISTRY)"
	@echo "  VERSION=$(VERSION)"

.PHONY: build
build: build-backend build-frontend ## Build all Docker images

.PHONY: build-backend
build-backend: ## Build backend Docker image
	@echo "$(GREEN)Building backend image...$(RESET)"
	docker build --platform linux/amd64 -f backend/Dockerfile.prod -t $(BACKEND_IMAGE):$(VERSION) backend/

.PHONY: build-frontend
build-frontend: ## Build frontend Docker image
	@echo "$(GREEN)Building frontend image...$(RESET)"
	docker build --platform linux/amd64 -f frontend/Dockerfile.prod -t $(FRONTEND_IMAGE):$(VERSION) frontend/

.PHONY: push
push: push-backend push-frontend ## Push all images to registry

.PHONY: push-backend
push-backend: ## Push backend image to registry
	@echo "$(GREEN)Pushing backend image...$(RESET)"
	docker push $(BACKEND_IMAGE):$(VERSION)

.PHONY: push-frontend
push-frontend: ## Push frontend image to registry
	@echo "$(GREEN)Pushing frontend image...$(RESET)"
	docker push $(FRONTEND_IMAGE):$(VERSION)

.PHONY: update-manifests
update-manifests: ## Update Kubernetes manifests with image tags
	@echo "$(GREEN)Updating Kubernetes manifests...$(RESET)"
	sed -i.bak 's|YOUR_REGISTRY/bus-guide-backend:latest|$(BACKEND_IMAGE):$(VERSION)|g' k8s/backend-deployment.yaml
	sed -i.bak 's|YOUR_REGISTRY/bus-guide-frontend:latest|$(FRONTEND_IMAGE):$(VERSION)|g' k8s/frontend-deployment.yaml
	rm -f k8s/*.bak

.PHONY: deploy
deploy: ## Deploy to Kubernetes
	@echo "$(GREEN)Deploying to Kubernetes...$(RESET)"
	kubectl apply -f k8s/configmap.yaml
	kubectl apply -f k8s/voicevox-deployment.yaml
	kubectl apply -f k8s/backend-deployment.yaml
	kubectl apply -f k8s/frontend-deployment.yaml

.PHONY: deploy-kustomize
deploy-kustomize: ## Deploy using Kustomize
	@echo "$(GREEN)Deploying with Kustomize...$(RESET)"
	kubectl apply -k k8s/

.PHONY: delete
delete: ## Delete all Kubernetes resources
	@echo "$(YELLOW)Deleting Kubernetes resources...$(RESET)"
	kubectl delete -f k8s/frontend-deployment.yaml --ignore-not-found
	kubectl delete -f k8s/backend-deployment.yaml --ignore-not-found
	kubectl delete -f k8s/voicevox-deployment.yaml --ignore-not-found
	kubectl delete -f k8s/configmap.yaml --ignore-not-found

.PHONY: status
status: ## Show deployment status
	@echo "$(GREEN)Checking deployment status...$(RESET)"
	@echo "\n$(YELLOW)Pods:$(RESET)"
	kubectl get pods -l app=bus-guide
	@echo "\n$(YELLOW)Deployments:$(RESET)"
	kubectl get deployments -l app=bus-guide
	@echo "\n$(YELLOW)Services:$(RESET)"
	kubectl get services -l app=bus-guide

.PHONY: logs
logs: ## Show logs from all components
	@echo "$(GREEN)Showing logs...$(RESET)"
	kubectl logs -l app=bus-guide --all-containers=true --tail=50

.PHONY: logs-backend
logs-backend: ## Show backend logs
	kubectl logs -f deployment/backend

.PHONY: logs-frontend
logs-frontend: ## Show frontend logs
	kubectl logs -f deployment/frontend

.PHONY: logs-voicevox
logs-voicevox: ## Show VOICEVOX logs
	kubectl logs -f deployment/voicevox

.PHONY: restart
restart: restart-backend restart-frontend restart-voicevox ## Restart all deployments

.PHONY: restart-backend
restart-backend: ## Restart backend deployment
	kubectl rollout restart deployment/backend

.PHONY: restart-frontend
restart-frontend: ## Restart frontend deployment
	kubectl rollout restart deployment/frontend

.PHONY: restart-voicevox
restart-voicevox: ## Restart VOICEVOX deployment
	kubectl rollout restart deployment/voicevox

.PHONY: scale-backend
scale-backend: ## Scale backend (usage: make scale-backend REPLICAS=3)
	kubectl scale deployment backend --replicas=$(REPLICAS)

.PHONY: scale-frontend
scale-frontend: ## Scale frontend (usage: make scale-frontend REPLICAS=3)
	kubectl scale deployment frontend --replicas=$(REPLICAS)

.PHONY: port-forward-backend
port-forward-backend: ## Port forward backend to localhost:8000
	kubectl port-forward deployment/backend 8000:8000

.PHONY: port-forward-frontend
port-forward-frontend: ## Port forward frontend to localhost:3000
	kubectl port-forward deployment/frontend 3000:80

.PHONY: describe
describe: ## Describe all deployments
	@echo "$(YELLOW)Backend:$(RESET)"
	kubectl describe deployment backend
	@echo "\n$(YELLOW)Frontend:$(RESET)"
	kubectl describe deployment frontend
	@echo "\n$(YELLOW)VOICEVOX:$(RESET)"
	kubectl describe deployment voicevox

.PHONY: events
events: ## Show recent Kubernetes events
	kubectl get events --sort-by='.lastTimestamp' | tail -20

.PHONY: top
top: ## Show resource usage
	@echo "$(YELLOW)Nodes:$(RESET)"
	kubectl top nodes
	@echo "\n$(YELLOW)Pods:$(RESET)"
	kubectl top pods -l app=bus-guide

.PHONY: cache-refresh
cache-refresh: ## Generate audio cache for all tourist spot guides
	@echo "$(GREEN)Generating audio cache...$(RESET)"
	cd backend && python3 scripts/generate_audio_cache.py

.PHONY: cache-clear
cache-clear: ## Clear all audio cache files
	@echo "$(YELLOW)Clearing audio cache...$(RESET)"
	rm -rf backend/cache/audio/*.wav.b64
	@echo "$(GREEN)Cache cleared$(RESET)"

.PHONY: cache-stats
cache-stats: ## Show audio cache statistics
	@echo "$(GREEN)Audio cache statistics:$(RESET)"
	@if [ -d backend/cache/audio ]; then \
		echo "Files: $$(ls backend/cache/audio/*.wav.b64 2>/dev/null | wc -l | tr -d ' ')"; \
		echo "Size:  $$(du -sh backend/cache/audio 2>/dev/null | cut -f1)"; \
	else \
		echo "No cache directory found"; \
	fi

.PHONY: all
all: build push update-manifests deploy status ## Build, push, and deploy everything

.DEFAULT_GOAL := help
