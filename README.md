# ConnectFourAI

A web-based Connect Four game featuring AI opponents powered by Minimax with Alpha-Beta Pruning and Monte Carlo Tree Search (MCTS). Built with Python and React, the project offers adjustable difficulty levels, interactive gameplay, and performance comparisons between AI algorithms.

## Tech Stack

- **Frontend:** React, JavaScript, Vite
- **Backend:** Python 3.11, FastAPI, Uvicorn
- **Testing:** Pytest, HTTPX

## Prerequisites

Make sure the following are installed:

- Python 3.11
- Node.js 20.19+ and npm
- Git

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ConnectFourAI
```

### 2. Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create and activate a virtual environment:

**Windows (PowerShell)**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the backend server:

```bash
python -m uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000

API Docs: http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a new terminal from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Frontend: http://localhost:5173

**Note:** Both servers must run in separate terminals during development.


## Gameplay Instructions

Once both the frontend and backend servers are running,
open http://localhost:5173 in your browser.

### Game Modes

- **Human vs. Human:** Two players take turns placing red
  and yellow pieces on the same board.
- **Human vs. AI:** The human plays as red, and the AI
  automatically responds with a yellow piece.

Select a game mode and click **New Game** to begin.

### Game Rules

- The board consists of 6 rows and 7 columns.
- Players take turns dropping pieces into a column.
- Pieces fall to the lowest available position.
- A player wins by connecting four pieces horizontally,
  vertically, or diagonally.
- Full columns cannot accept additional pieces.
- If the board is full and neither player wins, the game
  ends in a draw.
- No additional moves are allowed after the game ends.

### AI Difficulty

The Minimax AI supports three difficulty levels:

| Difficulty | Search Depth |
|------------|--------------|
| Easy       | 2            |
| Medium     | 4            |
| Hard       | 6            |

Select a difficulty and click **New Game** to apply it
to the next match.

Higher difficulty levels search deeper and may require
more processing time.

### Game Controls and Accessibility

- **Mouse:** Click a column to drop a piece.
- **Tab:** Navigate between controls and board columns.
- **Shift + Tab:** Navigate backward.
- **Left/Right Arrow Keys:** Navigate between columns.
- **Enter/Spacebar:** Drop a piece in the focused column.
- **New Game:** Reset the board and apply selected settings.
- **Refresh Board from Python:** Retrieve the current
  game state from the backend.

The board supports responsive layouts, accessible labels,
and screen reader announcements for game status.

### AI Performance Statistics

During Human vs. AI gameplay, the interface displays:

- AI algorithm
- Current match difficulty
- Decision time in milliseconds
- Number of search nodes explored by Minimax

Statistics update after AI moves and reset when a new
game begins.

MCTS gameplay integration is pending final team integration.


## Running Tests

From the `backend` directory with the virtual environment activated:

```bash
python -m pytest -v
```

## Project Structure

```text
ConnectFourAI/
├── backend/          # Python API and AI logic
│   ├── app/
│   ├── tests/
│   └── requirements.txt
├── frontend/         # React application
├── .gitignore
└── README.md
```

## Team

- **R01:** Diego Salas
- **R02:** April Perez
- **R03:** Jose Hidalgo

**CPSC 481 — Artificial Intelligence | Fall 2026**
