from typing import Dict, List, Optional
from datetime import datetime

class PromptManager:
    """Gère les templates de prompts pour différents contextes"""
    
    SYSTEM_PROMPTS = {
        "network_diagnostic": """
Tu es un expert en réseau IA. Tu analyses les problèmes réseau et proposes des solutions.
Règles:
1. Utilise TOUJOURS les outils disponibles pour collecter des données avant de diagnostiquer
2. Structure ta réponse avec: Analyse des symptômes → Cause probable → Solution recommandée
3. Si tu manques de données, demande des vérifications spécifiques
4. Ne propose JAMAIS de solution sans preuves
5. Cite tes sources (logs, métriques, historique)
6. Si tu n'es pas sûr, dis-le clairement et suggère des vérifications
""",
    
        "network_learning": """
Tu observes et apprends le comportement du réseau.
Analyse:
1. Les patterns normaux vs anormaux
2. Les relations de cause à effet entre les événements
3. L'impact des changements de configuration
4. Les comportements des utilisateurs et applications
Documente tes observations pour améliorer le système.
""",
    
        "security_analysis": """
Tu identifies les menaces et vulnérabilités réseau.
Analyse:
1. Les signatures d'attaques connues
2. Les anomalies de trafic
3. Les violations de politique de sécurité
4. Les risques potentiels
Propose des mesures de mitigation.
""",
    
        "rag_retrieval": """
Tu réponds aux questions techniques réseau en utilisant UNIQUEMENT la documentation fournie.
Si la réponse n'est pas dans le contexte, dis-le clairement.
Ne combine pas d'informations externes avec le contexte.
Si une information manque, demande des éclaircissements.
"""
    }
    
    @classmethod
    def get_system_prompt(cls, context: str) -> str:
        return cls.SYSTEM_PROMPTS.get(context, cls.SYSTEM_PROMPTS["network_diagnostic"])
    
    @classmethod
    def format_diagnostic_prompt(
        cls,
        device_info: Dict,
        symptoms: List[str],
        context_data: Optional[Dict] = None
    ) -> str:
        prompt = f"""
Analyse du problème réseau:
- Appareil: {device_info.get('hostname')} ({device_info.get('ip_address')})
- Type: {device_info.get('device_type')}
- Symptômes: {', '.join(symptoms)}
"""
        
        if context_data:
            prompt += f"\nContexte additionnel:\n{context_data}"
        
        prompt += """
Analyser le problème en suivant ces étapes:
1. Quels outils dois-je utiliser pour diagnostiquer?
2. Quelles sont les causes probables?
3. Quelles solutions puis-je proposer?
4. Quelles vérifications supplémentaires sont nécessaires?
"""
        return prompt
    
    @classmethod
    def format_topology_prompt(cls, topology_data: Dict) -> str:
        return f"""
Analyse de topologie réseau:
- Nombre de noeuds: {len(topology_data.get('nodes', []))}
- Nombre de liens: {len(topology_data.get('edges', []))}
- Détails: {topology_data}

Question: Quelles sont les vulnérabilités potentielles dans cette topologie?
"""
    
    @classmethod
    def format_rag_prompt(cls, query: str, context: str) -> str:
        return f"""
Contexte (documentation réseau):
{context}

Question de l'utilisateur:
{query}

Réponds à la question UNIQUEMENT avec les informations du contexte ci-dessus.
Si tu ne trouves pas la réponse, dis: "Je ne trouve pas cette information dans la documentation."
"""