**MLOps Evolution: Model Registry, Robust APIs, and Testing**
# Set up a Model Registry (using MLFlow) for managing model versions.
1. Local setup of the MLFlow Model Registry.  
   run "pip install mlflow" in terminal and setup in a notebook cell:
   <img width="1703" height="384" alt="image" src="https://github.com/user-attachments/assets/1b77a1f6-ca98-4642-a7a7-eb7d2c906c4e" />
2. Updated model-building script to register new model versions.
   <img width="1173" height="461" alt="register mlflow model-1" src="https://github.com/user-attachments/assets/a98da70b-2fac-4b67-b6cb-37772ed27234" />
   <img width="867" height="447" alt="register mlflow model-2" src="https://github.com/user-attachments/assets/b42b5886-9b83-4ec4-987b-f358a753fc7d" />
3. The FastAPI application now dynamically fetches the desired model version from the registry.  
   run "mlflow ui" in terminal and open "http://localhost:5000" to check the result:
   <img width="2291" height="661" alt="register mlflow model-3" src="https://github.com/user-attachments/assets/1226fe8d-8d60-4374-a9a7-629ae05950cd" />
   <img width="2252" height="879" alt="register mlflow model-4" src="https://github.com/user-attachments/assets/a36c1d5a-28c7-49d5-a8b3-db3c96c964c5" />
4. Load the model back for inference.
   <img width="840" height="280" alt="register mlflow model-5" src="https://github.com/user-attachments/assets/743385f9-ee19-49b6-a28d-5dfc5a051cc7" />

# Enhance FastAPI with Pydantic data validation for robustness.
1. API request body is defined using a Pydantic model.
2. Added String and Numeric Validations to input features for data quality control.
<img width="896" height="623" alt="basic data validation" src="https://github.com/user-attachments/assets/51a83473-0c83-4518-92b8-917af2c551ad" />

# Integrate basic testing into the application.
Implementation of basic unit tests including error tests(handling common incorrect inputs) using FastAPI's built-in testing utility.
<img width="1156" height="791" alt="image" src="https://github.com/user-attachments/assets/c1a98ff2-1805-4760-ae20-a2513a3e0863" />
<img width="1104" height="1018" alt="image" src="https://github.com/user-attachments/assets/0e63421e-b4c4-4f1b-b91a-38bbdffae651" />

# Implement Application and Model Versioning within the API.
1. The application version is set to '0.1.0' and displayed in the API metadata.
   <img width="1353" height="1524" alt="declare app version" src="https://github.com/user-attachments/assets/37166c38-7afc-4efb-bf49-f3a74501ac6a" />
2. Modify your API call: Add an optional parameter to specify model version.
   <img width="1416" height="1018" alt="image" src="https://github.com/user-attachments/assets/13204b9f-a1b5-43a6-aa47-ea0ad5b35a31" />
3. The prediction response now includes a 'metadata' object with: app version, model version, datetime of prediction.
   <img width="1357" height="672" alt="image" src="https://github.com/user-attachments/assets/dd4a0675-c43e-4085-9a76-164520a46c5d" />

Resource  
https://mlflow.org/docs/latest/ml/getting-started/registering-first-model/  
https://fastapi.tiangolo.com/tutorial/body/  
https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/  
https://fastapi.tiangolo.com/tutorial/testing/  
https://fastapi.tiangolo.com/tutorial/metadata/  
