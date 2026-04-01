🦄 Ponny C2 Framework
	Ponny C2 es un sistema de comando y control (C2) de arquitectura distribuida, diseñado para la gestión centralizada de nodos de red. El proyecto utiliza un stackmoderno basado en Django REST Framework y MySQL para garantizar la persistencia y velocidad en la ejecución de tareas.

🏗️ Arquitectura del Proyecto
	C2 Master: Implementado en Django, actúa como el cerebro del ecosistema, gestionando usuarios, planes y el historial de operaciones.

	Nodes: Puntos de presencia distribuidos que ejecutan los vectores de red mediante peticiones firmadas.

	MySQL Integration: Base de datos optimizada para el almacenamiento de logs de ataques y configuración de usuarios.

🛠️ Características Técnicas
	Modular Command System: Arquitectura basada en el patrón Command con herencia de clases para facilitar la adición de nuevas funciones.

	Dynamic Method Mapping: Configuración externa de métodos (.udp, .tcp, .amp) mediante payloads predefinidos.

	Service-Oriented: Capa de servicios desacoplada para la comunicación segura entre el C2 y los nodos de ejecución.