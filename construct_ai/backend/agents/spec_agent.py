import os
import json
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_postgres import PGVector
from langchain_core.prompts import ChatPromptTemplate
from ..database.session import DATABASE_URL

class SpecComplianceAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0) if os.getenv("OPENAI_API_KEY") else None
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small") if os.getenv("OPENAI_API_KEY") else None
        
        if self.embeddings:
            self.vector_store = PGVector(
                connection=DATABASE_URL,
                embeddings=self.embeddings,
                collection_name="project_documents",
                use_jsonb=True,
            )

    def check_compliance(self, submittal_id: str, master_spec_id: str = "master_spec_001") -> dict:
        if not self.llm or not self.embeddings:
            return {
                "status": "error", 
                "message": "OPENAI_API_KEY not set. Cannot run compliance check.",
                "deviations": []
            }
            
        try:
            # 1. Retrieve the vendor submittal chunks
            submittal_docs = self.vector_store.similarity_search(
                "equipment specifications parameters", 
                k=10, 
                filter={"doc_id": submittal_id}
            )
            submittal_text = "\n\n".join([doc.page_content for doc in submittal_docs])
            
            # If no submittal found, return early
            if not submittal_text:
                return {"status": "error", "message": f"No data found for submittal {submittal_id}", "deviations": []}

            # 2. Retrieve the relevant master spec chunks
            # We use the submittal text as the query to find relevant rules in the master spec
            spec_docs = self.vector_store.similarity_search(
                submittal_text[:1000],  # using a portion to search
                k=10,
                filter={"doc_type": "master_spec"}
            )
            spec_text = "\n\n".join([doc.page_content for doc in spec_docs])
            
            # 3. LLM Comparison
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an expert EPC Quality Assurance engineer. Your job is to strictly compare a Vendor Submittal against the Master Specification. If the vendor submittal deviates from or fails to meet the master specification, you must flag it. Output ONLY a JSON array of deviation objects, with keys: 'parameter', 'required_value', 'submitted_value', 'severity' (high, medium, low). If there are no deviations, output an empty JSON array []."),
                ("user", "MASTER SPECIFICATION:\n{master_spec}\n\nVENDOR SUBMITTAL:\n{vendor_submittal}\n\nList the deviations in JSON format.")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                "master_spec": spec_text,
                "vendor_submittal": submittal_text
            })
            
            # Parse the JSON response
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
                
            try:
                deviations = json.loads(content)
            except json.JSONDecodeError:
                deviations = []
                
            return {
                "status": "success",
                "submittal_id": submittal_id,
                "deviations": deviations,
                "is_compliant": len(deviations) == 0
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e), "deviations": []}
