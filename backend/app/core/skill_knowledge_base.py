"""Curated introductory learning estimates and recommended dependencies."""

SKILL_KNOWLEDGE_BASE = {
    "Python": {
        "category": "Programming",
        "difficulty": "Beginner",
        "estimated_hours": 30,
        "importance": 5,
        "prerequisites": [],
        "topics": [
            "Data types",
            "Functions",
            "Classes",
            "Packages"
        ],
        "project": "Build a data processing application",
        "resource": "https://docs.python.org/3/tutorial/"
    },
    "Docker": {
        "category": "DevOps",
        "difficulty": "Beginner",
        "estimated_hours": 15,
        "importance": 5,
        "prerequisites": [],
        "topics": [
            "Images and containers",
            "Dockerfiles",
            "Networking and volumes",
            "Compose"
        ],
        "project": "Containerize a FastAPI application",
        "resource": "https://docs.docker.com/get-started/"
    },
    "AWS": {
        "category": "Cloud Computing",
        "difficulty": "Intermediate",
        "estimated_hours": 30,
        "importance": 4,
        "prerequisites": [
            "Docker"
        ],
        "topics": [
            "IAM",
            "EC2",
            "S3",
            "Deployment and cost controls"
        ],
        "project": "Deploy a containerized application",
        "resource": "https://skillbuilder.aws/"
    },
    "Machine Learning": {
        "category": "Artificial Intelligence",
        "difficulty": "Intermediate",
        "estimated_hours": 40,
        "importance": 5,
        "prerequisites": [
            "Python"
        ],
        "topics": [
            "Supervised learning",
            "Unsupervised learning",
            "Evaluation",
            "Feature engineering"
        ],
        "project": "Build a classification model",
        "resource": "https://scikit-learn.org/stable/"
    },
    "PyTorch": {
        "category": "Artificial Intelligence",
        "difficulty": "Advanced",
        "estimated_hours": 35,
        "importance": 5,
        "prerequisites": [
            "Python",
            "Machine Learning"
        ],
        "topics": [
            "Tensors",
            "Autograd",
            "Neural networks",
            "Training and inference"
        ],
        "project": "Train a text classifier",
        "resource": "https://pytorch.org/tutorials/"
    },
    "Kubernetes": {
        "category": "DevOps",
        "difficulty": "Advanced",
        "estimated_hours": 35,
        "importance": 4,
        "prerequisites": [
            "Docker"
        ],
        "topics": [
            "Pods",
            "Deployments",
            "Services",
            "Scaling"
        ],
        "project": "Deploy a containerized API",
        "resource": "https://kubernetes.io/docs/tutorials/"
    }
}
