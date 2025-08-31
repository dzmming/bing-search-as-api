from xmlrpc import client
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse

import logging
import os  
import uvicorn
from contextlib import asynccontextmanager
  
from azure.ai.projects import AIProjectClient  
from azure.ai.agents.models import BingGroundingTool
from azure.identity import DefaultAzureCredential  
from dotenv import load_dotenv

# -----------------------------------------------------------------------------
# Logging setup
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,  # logging.DEBUG, WARNING or logging.INFO if you want less verbosity
    # format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
# logger = logging.getLogger(__name__)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

######### Uncomment this section to run locally##########
# load_dotenv()

######### Uncomment this section to run locally##########

# Global variables to store initialized resources
project_client = None
agent = None
bing_tool = None

# Constants
MODEL_NAME = os.environ.get("AZURE_OPENAI_MODEL_NAME")
AGENT_NAME = "bingsearch-agent"
AGENT_ENV_KEY = "BINGSEARCH_AGENT_ID"
INSTRUCTIONS = """You are a helpful search agent that provides accurate and relevant information based on web search results."""


logger.info("PROJECT_ENDPOINT:" + os.environ.get("PROJECT_ENDPOINT_ENV"))


class AzureAgentManager:
    """Singleton class to manage Azure AI agent and resources"""
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureAgentManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.project_client = None
            self.agent = None
            self.bing_tool = None
            self.credential = None
            self._initialized = True
    
    def create_agent(self, client: AIProjectClient):
        agent = client.agents.create_agent(  
                model=MODEL_NAME,  # Model deployment name
                name=AGENT_NAME,  
                instructions=INSTRUCTIONS,  
                tools=self.bing_tool.definitions,  
            )
    
        # with open(".env", "a") as f:
        #     f.write(f"\n{AGENT_ENV_KEY}={agent.id}")
        return agent


    def update_agent(client: AIProjectClient, agent_id: str):
        return client.agents.update_agent(
            agent_id=agent_id,
            model=MODEL_NAME,
            name=AGENT_NAME,
            instructions=INSTRUCTIONS
        )


    def get_agent(self, client: AIProjectClient, agent_id: str):
        """Retrieve an agent by its ID."""
        return client.agents.get_agent(agent_id=agent_id)

    async def initialize(self):
        """Initialize Azure resources once"""
        if self.agent is not None:
            logger.info("Agent already initialized, skipping...")
            return
            
        logger.info("Initializing Azure AI resources...")
        
        # Step 0: Validate environment variables  
        logger.info("Step 0: Validating environment variables...")  
        project_endpoint = os.environ.get("PROJECT_ENDPOINT_ENV")
        bing_connection_name = os.environ.get("BING_CONNECTION_NAME_ENV")
        model_name = os.environ.get("AZURE_OPENAI_MODEL_NAME")

        missing_vars = []
        if not project_endpoint:
            missing_vars.append("PROJECT_ENDPOINT_ENV")
        if not bing_connection_name:
            missing_vars.append("BING_CONNECTION_NAME_ENV")
        if not model_name:
            missing_vars.append("AZURE_OPENAI_MODEL_NAME")
        if missing_vars:
            raise EnvironmentError(
                f"Missing environment variable(s): {', '.join(missing_vars)}"
            )
        logger.info("Environment variables validated successfully.")
        
        try:
            # Step 1: Initialize the AI Project Client with default credentials  
            logger.info("Step 1: Initializing Azure AI Project Client...")  
            
            # Try different credential options based on environment
            credential_options = []
            
            # Option 1: User-assigned managed identity (for Azure App Service)
            # managed_identity_client_id = os.environ.get("AZURE_MANAGED_ID")
            # if managed_identity_client_id:
            #     print(f"  - Trying managed identity with client ID: {managed_identity_client_id}")
            #     try:
            #         from azure.identity import ManagedIdentityCredential
            #         self.credential = ManagedIdentityCredential(client_id=managed_identity_client_id)
            #         # Test the credential
            #         # token = self.credential.get_token("https://management.azure.com/.default")
            #         print("  ✅ Managed identity authentication successful")
            #     except Exception as e:
            #         print(f"  ❌ Managed identity failed: {e}")
            #         self.credential = None
            
            # # Option 2: Service Principal (Client ID + Secret)
            # if not self.credential:
            #     client_id = os.environ.get("AZURE_CLIENT_ID")
            #     client_secret = os.environ.get("AZURE_CLIENT_SECRET") 
            #     tenant_id = os.environ.get("AZURE_TENANT_ID")
                
            #     if client_id and client_secret and tenant_id:
            #         print(f"  - Trying service principal with client ID: {client_id}")
            #         try:
            #             from azure.identity import ClientSecretCredential
            #             self.credential = ClientSecretCredential(
            #                 tenant_id=tenant_id,
            #                 client_id=client_id,
            #                 client_secret=client_secret
            #             )
            #             # Test the credential
            #             token = self.credential.get_token("https://management.azure.com/.default")
            #             print(f"  ✅ Service principal authentication successful: {token}")
            #         except Exception as e:
            #             print(f"  ❌ Service principal failed: {e}")
            #             self.credential = None
            
            # Option 3: DefaultAzureCredential (fallback)
            managed_identity_client_id = os.environ.get("AZURE_MANAGED_ID")
            if not self.credential:
                logger.info("  - Trying DefaultAzureCredential...")
                try:
                    self.credential = DefaultAzureCredential(
                        exclude_shared_token_cache=True,
                        exclude_visual_studio_code_credential=True,
                        exclude_environment_credential=True,  # 排除环境变量凭据
                        exclude_workload_credential=True,  # 排除工作负载凭据
                        exclude_azure_cli_credential=False,   # 保留 Azure CLI 凭据
                        exclude_managed_identity_credential=False,  # 保留托管标识凭据
                        managed_identity_client_id=managed_identity_client_id
                    )
                    # Test the credential
                    token = self.credential.get_token("https://management.azure.com/.default")
                    logger.info(f"  ✅ DefaultAzureCredential authentication successful: {token}")
                except Exception as e:
                    logger.warning(f"  ❌ DefaultAzureCredential failed: {e}")
                    self.credential = None
            
            # If no credential worked, raise an error with helpful information
            if not self.credential:
                error_msg = """
                    ❌ Authentication Failed: No valid Azure credentials found.
                        
                    Please configure one of the related authentication.

                    """
                raise EnvironmentError(error_msg)

            self.project_client = AIProjectClient(
                credential=self.credential,
                endpoint=project_endpoint
            )  
            logger.info("Azure AI Project Client initialized.")
            
            # Step 2: Enable the Grounding with Bing search tool
            logger.info("Step 2: Enabling Bing Grounding Tool...")
            self.bing_tool = BingGroundingTool(connection_id=bing_connection_name)
            logger.info("Bing tool initialized.")

            # Step 3: Create an agent with the Bing Grounding tool  
            
            agent_id = os.getenv(AGENT_ENV_KEY)
            logger.info(f"Agent ID: {agent_id}")

            if not agent_id:
                print("Step 3: Creating agent with Bing Grounding Tool...")  
                self.agent = self.create_agent(self.project_client)
            else:
                print("Step 3: Getting agent with Bing Grounding Tool...")  
                self.agent = self.get_agent(self.project_client, agent_id)
            
        except Exception as e:
            logger.warning(f"Failed to initialize Azure resources: {e}")
            raise

    
    async def cleanup(self):
        """Clean up resources when shutting down"""
        if self.agent and self.project_client:
            try:
                print("Cleaning up resources...")
                self.project_client.agents.delete_agent(self.agent.id)
                print(f"Deleted agent (ID: {self.agent.id})")
            except Exception as e:
                logger.warning(f"Error during cleanup: {e}")

# Create global instance
agent_manager = AzureAgentManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - startup and shutdown events"""
    # Startup
    logger.info("Starting up application...")
    try:
        await agent_manager.initialize()
        logger.info("--------Application startup completed successfully.------")
    except Exception as e:
        logger.warning(f"Failed to start application: {e}")
        raise
    
    yield
    
    # # Shutdown
    # logger.info("Shutting down application...")
    # await agent_manager.cleanup()
    logger.info("----------Application shutdown completed.-----------")

#Create the FastAPI application with optional metadata
app = FastAPI(
    title="My Bing Search API",
    description="An FastAPI application with a /search endpoint, complete with automatic Swagger docs at /docs.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def redirect_to_docs():
    logger.info("home page: ****** redirect_to_docs ***********")

    return RedirectResponse("/docs")


@app.get("/search", summary="Search Endpoint", description="Accepts a query string and returns search results with citations.")
async def search(query: str = Query(..., description="Search query")):
    """
    Search endpoint that accepts a query string and returns search results with citations.
    
    Args:
        query (str): The search query provided by the user.
        
    Returns:
        dict: A dictionary containing:
            - query: The original search query
            - response: The search response from the agent
            - citations: List of citation URLs used in the response
            - status: Status of the search (success, failed, no_response)
            - thread_id: ID of the conversation thread
            - agent_id: ID of the Azure AI agent
    """ 
    try:
        # Check if agent is initialized
        if agent_manager.agent is None:
            raise HTTPException(
                status_code=500, 
                detail="Azure AI agent not initialized. Please check server logs for initialization errors."
            )
        
        logger.info(f"******Processing search query: {query}")
        
        # Step 1: Create a conversation thread  
        logger.info("Step 1: Creating conversation thread...")  
        thread = agent_manager.project_client.agents.threads.create()
        logger.info(f"Created thread, ID: {thread.id}")

        # Step 2: Add a user message to the thread  
        logger.info("Step 2: Adding user message to the thread...")  
        user_message = agent_manager.project_client.agents.messages.create(  
            thread_id=thread.id,  
            role="user",  
            content=query  
        )  
        logger.info(f"Created user message, message ID: {user_message.id}")  

        # Step 3: Run the agent  
        logger.info("Step 3: Running the agent...")  
        run = agent_manager.project_client.agents.runs.create_and_process(
            thread_id=thread.id,  
            agent_id=agent_manager.agent.id  
        )  
        logger.info(f"Run finished with status: {run.status}")  

        if run.status == "failed":  
            logger.info(f"Run failed: {run.last_error}")
            return {
                "query": query,
                "response": f"Search failed: {run.last_error}",
                "citations": [],
                "status": "failed",
                "thread_id": thread.id
            }
        else:  
            # Step 4: Retrieve and return the agent's response  
            logger.info("Step 4: Retrieving agent's response...")  
            messages = agent_manager.project_client.agents.messages.list(thread_id=thread.id)  
            
            # Find the latest agent message
            agent_message = None
            # logger.info(messages)
            logger.info('---------------------------------')
            for message in messages:
                logger.info(f"Role: {message.role}, Content: {message.content}")
                role_str = str(getattr(message, "role", "")).lower()
                if role_str == "messagerole.agent":
                    agent_message = message
                    break
            logger.info({"response": agent_message})

            if agent_message and agent_message.content:
                # Extract text content from the message
                content_text = ""
                for content_item in agent_message.content:
                    if hasattr(content_item, 'text') and hasattr(content_item.text, 'value'):
                        content_text += content_item.text.value
                    elif hasattr(content_item, 'value'):
                        content_text += str(content_item.value)
                    else:
                        content_text += str(content_item)

                # Extract citation URLs from the message
                citation_urls = []
                for citation_item in agent_message.url_citation_annotations:
                    if hasattr(citation_item, 'type') and hasattr(citation_item, 'url_citation') and hasattr(citation_item.url_citation, 'url'):
                        citation_urls.append(citation_item.url_citation.url)

                logger.info({"citations": citation_urls})

                return {
                    "query": query,
                    "response": content_text,
                    "citations": citation_urls,
                    "status": "success",
                    "thread_id": thread.id,
                    "agent_id": agent_manager.agent.id
                }
            else:
                return {
                    "query": query,
                    "response": "No response received from agent",
                    "citations": [],
                    "status": "no_response",
                    "thread_id": thread.id,
                    "agent_id": agent_manager.agent.id
                }
            
    except Exception as e:
        logger.error(f"Error processing search query: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/health", summary="Health Check", description="Check if the API and Azure AI agent are healthy.")
async def health_check():
    """
    Health check endpoint to verify if the API and Azure AI agent are properly initialized.
    
    Returns:
        dict: Health status information.
    """
    try:
        is_healthy = agent_manager.agent is not None and agent_manager.project_client is not None
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "agent_initialized": agent_manager.agent is not None,
            "project_client_initialized": agent_manager.project_client is not None,
            "agent_id": agent_manager.agent.id if agent_manager.agent else None
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "agent_initialized": False,
            "project_client_initialized": False
        }


# -----------------------------------------------------------------------------
# Main Entrypoint
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    logger.info("Starting server via uvicorn")
    uvicorn.run(app, host="127.0.0.1", port=8091)