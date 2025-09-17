import uuid

class BusinessProcess:
    def __init__(self, name, description, criticality, rto_minutes, rpo_minutes):
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.criticality = criticality # High, Medium, Low
        self.rto_minutes = rto_minutes # Recovery Time Objective
        self.rpo_minutes = rpo_minutes # Recovery Point Objective
        self.linked_services = {} # {service_id: {"impact_level": "High", "dependency_type": "Supports"}}

    def __repr__(self):
        return (f"Process(ID={self.id[:4]}..., Name='{self.name}', Criticality='{self.criticality}', "
                f"RTO={self.rto_minutes}min, RPO={self.rpo_minutes}min)")

class ITService:
    def __init__(self, name, description, initial_rto_minutes=None, initial_rpo_minutes=None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.rto_minutes = initial_rto_minutes # Derived or manually set
        self.rpo_minutes = initial_rpo_minutes # Derived or manually set
        self.continuity_requirements = [] # [{"type": "Backup Frequency", "value": "Daily"}]
        self.dependent_processes = {} # {process_id: {"impact_level": "High", "dependency_type": "Relies On"}}

    def __repr__(self):
        rto_str = f"{self.rto_minutes}min" if self.rto_minutes is not None else "N/A"
        rpo_str = f"{self.rpo_minutes}min" if self.rpo_minutes is not None else "N/A"
        return (f"Service(ID={self.id[:4]}..., Name='{self.name}', RTO={rto_str}, RPO={rpo_str})")

class BCMApp:
    def __init__(self):
        self.processes = {} # {process_id: BusinessProcess_object}
        self.services = {}  # {service_id: ITService_object}
        print("BCM-IT Continuity Hub Initialized.")

    def create_process(self, name, description, criticality, rto_minutes, rpo_minutes):
        process = BusinessProcess(name, description, criticality, rto_minutes, rpo_minutes)
        self.processes[process.id] = process
        print(f"Created Process: {process.name}")
        return process

    def create_service(self, name, description):
        service = ITService(name, description)
        self.services[service.id] = service
        print(f"Created Service: {service.name}")
        return service

    def link_process_to_service(self, process_id, service_id, dependency_type, impact_level):
        process = self.processes.get(process_id)
        service = self.services.get(service_id)

        if not process:
            print(f"Error: Process with ID {process_id} not found.")
            return False
        if not service:
            print(f"Error: Service with ID {service_id} not found.")
            return False

        process.linked_services[service_id] = {
            "dependency_type": dependency_type,
            "impact_level": impact_level
        }
        service.dependent_processes[process_id] = {
            "dependency_type": dependency_type,
            "impact_level": impact_level
        }
        print(f"Linked '{process.name}' to '{service.name}' (Type: {dependency_type}, Impact: {impact_level})")
        self._update_service_continuity_objectives(service_id) # Update RTO/RPO based on linked process
        return True

    def _update_service_continuity_objectives(self, service_id):
        service = self.services[service_id]
        if not service.dependent_processes:
            service.rto_minutes = None
            service.rpo_minutes = None
            return

        # Derive service RTO/RPO from the MOST CRITICAL linked process
        # (i.e., the lowest RTO/RPO minutes among dependent processes)
        min_rto = float('inf')
        min_rpo = float('inf')

        for proc_id in service.dependent_processes:
            process = self.processes[proc_id]
            if process.rto_minutes < min_rto:
                min_rto = process.rto_minutes
            if process.rpo_minutes < min_rpo:
                min_rpo = process.rpo_minutes
        
        service.rto_minutes = min_rto
        service.rpo_minutes = min_rpo
        print(f"Updated Service '{service.name}' RTO to {service.rto_minutes}min and RPO to {service.rpo_minutes}min based on dependent processes.")


    def add_service_continuity_requirement(self, service_id, req_type, req_value, rationale=""):
        service = self.services.get(service_id)
        if not service:
            print(f"Error: Service with ID {service_id} not found.")
            return False
        
        requirement = {"type": req_type, "value": req_value, "rationale": rationale}
        service.continuity_requirements.append(requirement)
        print(f"Added requirement to '{service.name}': {req_type} = {req_value}")
        return True

    def show_all_processes(self):
        print("\n--- All Business Processes ---")
        if not self.processes:
            print("No processes defined.")
            return
        for pid, process in self.processes.items():
            print(process)
            for sid, dep_info in process.linked_services.items():
                service = self.services[sid]
                print(f"    -> Depends on Service: '{service.name}' (Type: {dep_info['dependency_type']}, Impact: {dep_info['impact_level']})")
        print("----------------------------")

    def show_all_services(self):
        print("\n--- All IT Services ---")
        if not self.services:
            print("No services defined.")
            return
        for sid, service in self.services.items():
            print(service)
            if service.dependent_processes:
                print("    - Supports Processes:")
                for pid, dep_info in service.dependent_processes.items():
                    process = self.processes[pid]
                    print(f"        '{process.name}' (Type: {dep_info['dependency_type']}, Impact: {dep_info['impact_level']})")
            if service.continuity_requirements:
                print("    - Continuity Requirements:")
                for req in service.continuity_requirements:
                    print(f"        {req['type']}: {req['value']} (Rationale: {req['rationale'] or 'N/A'})")
        print("-----------------------")

    def simulate_service_outage(self, service_id):
        service = self.services.get(service_id)
        if not service:
            print(f"Error: Service with ID {service_id} not found.")
            return

        print(f"\n--- Simulating Outage for IT Service: '{service.name}' ---")
        if not service.dependent_processes:
            print(f"No business processes directly depend on '{service.name}'.")
            return

        affected_processes_summary = []
        for proc_id in service.dependent_processes:
            process = self.processes[proc_id]
            dep_info = service.dependent_processes[proc_id]
            affected_processes_summary.append({
                "name": process.name,
                "criticality": process.criticality,
                "rto_process": process.rto_minutes,
                "rpo_process": process.rpo_minutes,
                "impact_level": dep_info['impact_level']
            })
        
        print(f"The following Business Processes are affected by the outage of '{service.name}':")
        for proc_data in affected_processes_summary:
            print(f"  - Process: '{proc_data['name']}'")
            print(f"    Criticality: {proc_data['criticality']}")
            print(f"    Process RTO: {proc_data['rto_process']} minutes")
            print(f"    Process RPO: {proc_data['rpo_process']} minutes")
            print(f"    Dependency Impact: {proc_data['impact_level']}")
        
        print("\n--- Outage Simulation Complete ---")
        print("This highlights processes that need alternative plans or recovery efforts if this service fails.")


# --- Main Application Workflow ---
if __name__ == "__main__":
    app = BCMApp()

    # 1. Create Business Processes
    proc_order_fulfillment = app.create_process(
        "Order Fulfillment", "End-to-end process from order placement to delivery.", "High", 60, 30
    )
    proc_customer_onboarding = app.create_process(
        "Customer Onboarding", "Process for new customers joining.", "Medium", 240, 120
    )
    proc_payroll = app.create_process(
        "Payroll Processing", "Monthly employee salary disbursement.", "High", 120, 60
    )

    # 2. Create IT Services
    svc_crm_system = app.create_service("CRM System", "Manages customer interactions and data.")
    svc_erp_backend = app.create_service("ERP Backend", "Handles inventory, orders, and financial data.")
    svc_payment_gateway = app.create_service("Payment Gateway", "Processes online payments.")
    svc_hr_platform = app.create_service("HR Platform", "Manages employee data and payroll.")
    svc_database = app.create_service("Core Database", "Underlying database for multiple applications.")


    # 3. Link Processes to Services
    app.link_process_to_service(proc_order_fulfillment.id, svc_crm_system.id, "Directly Relies On", "High")
    app.link_process_to_service(proc_order_fulfillment.id, svc_erp_backend.id, "Directly Relies On", "High")
    app.link_process_to_service(proc_order_fulfillment.id, svc_payment_gateway.id, "Directly Relies On", "High")
    app.link_process_to_service(proc_customer_onboarding.id, svc_crm_system.id, "Directly Relies On", "Medium")
    app.link_process_to_service(proc_payroll.id, svc_hr_platform.id, "Directly Relies On", "High")
    app.link_process_to_service(proc_payroll.id, svc_database.id, "Supports", "High") # Example of deeper dependency

    # Let's also link CRM and ERP to the Core Database to show chaining
    app.link_process_to_service(proc_order_fulfillment.id, svc_database.id, "Indirectly Relies On", "High") 
    # NOTE: In a real app, this might be automatically inferred, but for mockup, we're explicit.

    # 4. Add Continuity Requirements to Services
    app.add_service_continuity_requirement(
        svc_crm_system.id, "Backup Frequency", "Every 4 hours", 
        f"To meet RPO of {svc_crm_system.rpo_minutes}min for linked processes."
    )
    app.add_service_continuity_requirement(
        svc_crm_system.id, "Failover Mechanism", "Active-Passive Cluster", 
        f"To meet RTO of {svc_crm_system.rto_minutes}min for linked processes."
    )
    app.add_service_continuity_requirement(
        svc_payment_gateway.id, "Redundancy", "Geographically Distributed Active-Active", 
        f"Critical for RTO of {svc_payment_gateway.rto_minutes}min."
    )
    app.add_service_continuity_requirement(
        svc_database.id, "Replication", "Synchronous Cross-AZ", 
        f"Essential for RPO of {svc_database.rpo_minutes}min."
    )


    # 5. Display everything
    app.show_all_processes()
    app.show_all_services()

    # 6. Simulate an outage (core BCM functionality)
    app.simulate_service_outage(svc_erp_backend.id)
    app.simulate_service_outage(svc_crm_system.id)
    app.simulate_service_outage(svc_database.id) # Show impact of a foundational service
