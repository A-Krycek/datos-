# Assignment: Phase D TOGAF – Technological Infrastructure

**Topic:** Technological Infrastructure according to TOGAF Phase D  
**Objective:** To understand the key components of technology architecture and how they are documented using catalogs, matrices, and diagrams.  
**Academic Context:** UIDE / ASU — Enterprise Architecture & Integration  

---

## Section 1: Short Answer Questions

### 1. Briefly define what a technology architecture is according to TOGAF.
> According to TOGAF, **Technology Architecture (Phase D)** describes the structure, classification, and interaction of technology services and technology components (both hardware and software infrastructure). It defines the logical and physical IT building blocks, platforms, hosting environments, networks, and communication links required to enable the deployment and execution of business, data, and application services across the enterprise.

### 2. Name the two essential catalogs used in Phase D and state the purpose of each.
> 1. **Technology Standards Catalog:**  
>    * **Purpose:** Documents the agreed-upon technology standards, conventions, approved platforms, protocols, and lifecycle statuses (e.g., strategic, emerging, retiring, decommissioned) across the organization to enforce IT governance, ensure compatibility, and prevent vendor lock-in.
> 2. **Technology Portfolio Catalog:**  
>    * **Purpose:** Maintains a comprehensive, structured inventory of all technology assets, hardware equipment, operating systems, database engines, licenses, and infrastructure services currently deployed and active in the enterprise.

### 3. List three types of diagrams or matrices used in Phase D and describe them in your own words.
> 1. **Application/Technology Matrix (Matrix):**  
>    * A mapping tool that shows the explicit relationship between software applications and the underlying technology platforms (servers, runtimes, database instances, and cloud services) that host them. It is crucial for impact analysis and technology dependency tracking.
> 2. **Environments and Locations Diagram (Diagram):**  
>    * A visual representation that depicts which technology environments (e.g., Development, Testing/QA, Staging, Production) are physically or logically deployed across various geographic sites, branches, on-premise data centers, and public cloud availability zones.
> 3. **Network and Communications Diagram (Diagram):**  
>    * An architectural layout illustrating the networking topology, subnets, routers, firewalls, gateways, bandwidth, and communication protocols interconnecting technology components and client devices across distinct security zones.

---

## Section 2: Comparative Table

| Element | What does it represent? | Concrete Example |
| :--- | :--- | :--- |
| **Physical Technology Component** | A tangible hardware device, physical/virtual server instance, appliance, or commercially procured software product (COTS) that implements or hosts logical components within the infrastructure. | Dell PowerEdge R750 Server running Ubuntu Linux 24.04 LTS (or an AWS EC2 `t3.micro` instance). |
| **Technology Service** | A discrete, reusable capability delivered by the technology infrastructure/platform to support application and business workflows, hiding underlying hardware/OS implementation details. | Relational Database Management Service (RDBMS via PostgreSQL / Amazon RDS) or Identity & Authentication Service (OAuth2 / Keycloak). |
| **Network and Communications Diagram** | An architectural visualization depicting the physical and logical communication routes, network devices, subnets, and security boundaries that connect distributed systems and users. | An AWS VPC network diagram displaying Public/Private Subnets, Internet Gateway, Route Tables, Security Groups, and a site-to-site VPN connection. |

---

## Section 3: Concept Matching

* **`C`** **Technology Standards Catalog**  
  *(C. A catalog that documents the agreed-upon technology standards for the entire enterprise.)*

* **`D`** **Application/Technology Matrix**  
  *(D. A matrix that maps applications to the technology platforms they run on.)*

* **`B`** **Processing Diagram**  
  *(B. A diagram that focuses on deployable units of code and how they are deployed on the technology platform.)*

* **`A`** **Technology Portfolio Catalog**  
  *(A. A catalog that identifies and records all technology used across the enterprise.)*
