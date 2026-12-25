import uvicorn
import os
from dotenv import load_dotenv
load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    reload = os.getenv("ENV", "production") == "development"
    uvicorn.run("src.app:app", host="0.0.0.0", port=port, reload=reload)
    