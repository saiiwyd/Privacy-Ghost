# Privacy Ghost Architecture

The system utilizes a Monorepo strategy:

- **Web**: Next.js application for the user interface.
- **Server**: FastAPI application for orchestration.
- **Agents**: 
  - `agent-desktop`: Python scripts running Nmap locally.
  - `agent-mobile`: React Native app for on-the-go scanning.
- **Shared**: Common configurations, schemas, and assets.
