# CyberDudeBivash SecureVault

Zero-trust credential manager with AI risk scoring  
© 2026 CyberDudeBivash Pvt. Ltd. All rights reserved.

## Quick Start

```bash
docker compose up --build
Then open:
http://localhost:8000/health
http://localhost:8000/docs (Swagger UI)
Powered by CyberDudeBivash™ Authority.
text### .gitignore
pycache/
*.pyc
*.pyo
*.pyd
.Python
securevault.db
.env
text**Next steps after saving all files:**

1. Delete old `securevault.db` if it exists (to avoid schema mismatch)
2. Run in your project folder:
docker compose down
docker compose up --build
text3. Watch the logs — you should see Uvicorn starting successfully
4. Test `http://localhost:8000/health`

