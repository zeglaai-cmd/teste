"""
Activity Registry - Registro de atividades
"""

def register_basic_activities(engine):
    """Registrar atividades básicas"""
    
    try:
        from src.activities.basic import (
            execute_log_activity, execute_delay_activity, execute_variable_activity
        )
        
        engine.activity_registry.register("system.log", execute_log_activity)
        engine.activity_registry.register("system.delay", execute_delay_activity) 
        engine.activity_registry.register("system.variable", execute_variable_activity)
        
        print("✅ Atividades básicas registradas")
        
    except ImportError as e:
        print(f"⚠️ Erro ao registrar atividades: {e}")
