
run：

python -m uvicorn main:app --reload

python -m uvicorn main:app --port 8081 --reload

http://127.0.0.1:8000/docs

http://localhost:8000/search?query=<your_search_query>

Startup Command:
runserver.sh

python main.py


关于权限
使用Managed identity, 创建一MI,并分配给bingsearch webapp, 代码中通过MI 认证cred
AI froundry 对 以上MI分配角色： Azure AI User


app Principal:  add role for web app(Reader) and AI froundry(Azure AI User)



支持https请求--
python run_https.py

名称→SCM_DO_BUILD_DURING_DEPLOYMENT
值→ true

cd src
zip -r bingsearch_backend.zip certs 
zip -j bingsearch_backend.zip ./requirements.txt  ./*.py runserver.sh
生成bingsearch_backend.zip文件


2)	#deploy the fastapi backend webapp to the stagingBingApi SLOT 

az webapp deployment source config-zip --resource-group "rg_aoai_accelerator_lkk" --name "bingsearch-api-app"  --src "bingsearch_backend.zip" 

az webapp deploy --name "bingsearch-api-app" --resource-group rg_aoai_accelerator_lkk --src-path bingsearch_backend.zip  --type zip


az webapp deployment source config-zip --resource-group "rg_aoai_accelerator_lkk" --name "zhademo-bingsearch-app"  --src "bingsearch_backend.zip" 



az webapp deployment source config-zip --resource-group "rg-test-py-app" --name "app-web-cjylvvehyk3du"  --src "bingsearch_backend.zip" 






az webapp deployment source config-zip --resource-group "RG-OpenaiRAG-POC" --name "webApp-Backend-BotId-lkk-ohxyuvpzcylzer2"  --src "bingsearch_backend.zip" --slot stagingBingApi


# Change these values to the ones used to create the App Service.
RESOURCE_GROUP_NAME='msdocs-python-webapp-quickstart'
APP_SERVICE_NAME='msdocs-python-webapp-quickstart-123'

