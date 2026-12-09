
# ConnectFourAI

A web-based Connect Four game featuring AI opponents powered by **Minimax with Alpha-Beta Pruning** and **Monte Carlo Tree Search (MCTS)**.

Built with Python, FastAPI, and React, the project offers adjustable difficulty levels, interactive gameplay, and performance comparisons between AI algorithms.

## Tech Stack

- **Frontend:** React, JavaScript, Vite
- **Backend:** Python 3.11, FastAPI, Uvicorn
- **AI Algorithms:** Minimax with Alpha-Beta Pruning, MCTS
- **Testing:** Pytest, HTTPX
- **Development Tools:** npm, Concurrently, Ruff

## Prerequisites

Make sure the following are installed:

- Python 3.11
- Node.js 20.19+ and npm
- Git

**Note:** The unified development startup command is currently configured for Windows.

## Installation & Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/P4TOO/ConnectFourAI.git
cd ConnectFourAI
```

### 2. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a Python 3.11 virtual environment:

```powershell
py -3.11 -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Return to the project root:

```powershell
cd ..
```

### 3. Install Frontend and Development Dependencies

Install frontend dependencies:

```powershell
cd frontend
npm ci
cd ..
```

Install the root development dependencies, including Concurrently:

```powershell
npm ci
```

### 4. Start the Application

From the project root, run:

```powershell
npm run dev
```

This command launches both servers simultaneously using **Concurrently**.

| Service | URL |
|---------|-----|
| React Frontend | http://localhost:5173 |
| FastAPI Backend | http://localhost:8000 |
| Interactive API Documentation | http://localhost:8000/docs |

Open **http://localhost:5173** in your browser to play ConnectFourAI.

The unified startup command automatically uses the Python interpreter located inside `backend/.venv`, so manual activation of the virtual environment is not required when launching the application.

Press `Ctrl+C` in the terminal to stop both servers.

### Alternative: Start Servers Individually

Both servers can still be started independently for debugging.

**Backend (from the project root):**

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Frontend (in a separate terminal from the project root):**

```powershell
cd frontend
npm run dev
```

## System Architecture

ConnectFourAI follows a layered architecture consisting of three main components.

### Frontend — React

The frontend handles:

- Interactive Connect Four board.
- Game mode and AI algorithm selection.
- Difficulty configuration.
- Turn indicators and game results.
- AI performance statistics.
- Communication with the FastAPI backend.

### Backend — FastAPI

The backend is responsible for:

- Creating and managing game sessions.
- Maintaining the authoritative game state.
- Validating player moves.
- Enforcing turn order and game rules.
- Detecting wins and draws.
- Dispatching AI requests to the selected algorithm.
- Returning updated game states and AI metrics.

### AI Engine

The backend supports two interchangeable AI algorithms:

- **Minimax with Alpha-Beta Pruning**
- **Monte Carlo Tree Search (MCTS)**

Both algorithms operate on simulated copies of the game state to avoid modifying the active game during move selection.

### Communication Flow

1. The user makes a move through the React interface.
2. React sends the move to FastAPI through an HTTP request.
3. The backend validates and applies the move.
4. If playing against AI, React requests an automatic AI turn.
5. FastAPI dispatches the request to Minimax or MCTS based on the selected algorithm.
6. The AI evaluates the game and selects a legal column.
7. The backend applies the AI move to the active game.
8. FastAPI returns the updated game state and available performance metrics.
9. React updates the board and displays the results.

This architecture separates presentation, game rules, and AI decision-making.

## Gameplay Instructions

Once the application is running, open http://localhost:5173 in your browser.

### Game Modes

- **Human vs. Human:** Two players alternate turns on the same board.
- **Human vs. AI:** The human plays as Player 1, and the AI automatically responds as Player 2.

Select a game mode and click **New Game** to begin.

### Game Rules

- The board consists of 6 rows and 7 columns.
- Players alternate turns dropping pieces into columns.
- Pieces fall to the lowest available position.
- A player wins by connecting four pieces horizontally, vertically, or diagonally.
- Full columns cannot accept additional pieces.
- If the board is full and neither player wins, the game ends in a draw.
- No additional moves are allowed after the game ends.

## AI Algorithms

### Minimax with Alpha-Beta Pruning

Minimax is a recursive game-tree search algorithm designed for two-player adversarial games.

The algorithm alternates between:

- **Maximizing player:** Selects moves that maximize the AI's evaluation score.
- **Minimizing player:** Assumes the opponent chooses moves that minimize the AI's score.

Minimax evaluates possible future game states up to a specified search depth.

When the depth limit is reached, a heuristic evaluation function estimates the quality of the board based on factors such as:

- Winning opportunities.
- Opponent threats.
- Connected-piece patterns.
- Center-column control.

**Alpha-Beta Pruning** optimizes Minimax by eliminating search branches that cannot influence the final decision.

The implementation maintains two bounds:

- **Alpha:** The best score guaranteed to the maximizing player so far.
- **Beta:** The best score guaranteed to the minimizing player so far.

When `alpha >= beta`, the algorithm stops exploring the remaining branches of that subtree.

This reduces unnecessary computation without changing the Minimax result at the same search depth.

### Monte Carlo Tree Search (MCTS)

MCTS is a simulation-based search algorithm that estimates promising moves through repeated simulated games.

The implementation uses simulations to evaluate possible actions and select a move based on search results.

MCTS also checks for immediate tactical situations, such as winning moves and necessary defensive moves.

The simulation budget depends on the selected difficulty level.

## AI Difficulty

Both algorithms support three difficulty levels:

| Difficulty | Minimax Search Depth | MCTS Simulation Budget |
|------------|----------------------|------------------------|
| Easy | 2 | 50 |
| Medium | 4 | 150 |
| Hard | 6 | 400 |

Minimax difficulty determines how many moves ahead the algorithm searches.

MCTS difficulty determines the maximum number of simulations used during move selection.

Higher difficulty settings generally require more computation.

Select an algorithm and difficulty, then click **New Game** to apply the settings to the next match.

## Game Controls and Accessibility

- **Mouse:** Click a column to drop a piece.
- **Tab:** Navigate between controls and board columns.
- **Shift + Tab:** Navigate backward.
- **Left/Right Arrow Keys:** Navigate between columns.
- **Enter/Spacebar:** Drop a piece into the focused column.
- **New Game:** Reset the board and apply selected settings.
- **Refresh Board from Python:** Retrieve the current game state from the backend.

The frontend supports responsive layouts for desktop and mobile devices.

Additional accessibility features include:

- Accessible control labels.
- Keyboard navigation.
- Screen reader announcements.
- Loading indicators during AI turns.
- Error messages for invalid actions.
- Winner and draw notifications.

## AI Performance Statistics

During Human vs. AI gameplay, the frontend displays available performance information.

Metrics include:

- Selected AI algorithm.
- Current match difficulty.
- Decision time in milliseconds.
- Number of search nodes explored by Minimax.

Metrics are returned through the backend API after an AI decision.

Statistics update following AI turns and reset when a new game begins.

**Note:** MCTS simulation-count reporting is a possible future enhancement.

## Running Tests

### Backend Tests

Navigate to the backend directory:

```powershell
cd backend
```

Run the complete automated test suite:

```powershell
python -m pytest -q
```

For more detailed test output:

```powershell
python -m pytest -v
```

The backend test suite covers:

- Board initialization and piece placement.
- Turn management and move validation.
- Win and draw detection.
- Game-state cloning.
- Minimax move selection.
- Alpha-Beta Pruning.
- MCTS move selection.
- AI difficulty configurations.
- API endpoints and game-state management.
- Automatic AI gameplay.

### Backend Formatting and Linting

Run Ruff from the `backend` directory:

```powershell
python -m ruff format --check app tests
python -m ruff check app tests
```

Some existing files may contain formatting or lint warnings. These checks are separate from the automated gameplay tests.

### Frontend Validation

Navigate to the frontend directory from the project root:

```powershell
cd frontend
```

Run ESLint:

```powershell
npm run lint
```

Verify the production build:

```powershell
npm run build
```

## Project Structure

```text
ConnectFourAI/
├── backend/                # FastAPI backend and AI engine
│   ├── app/
│   │   ├── ai/             # Minimax, MCTS, evaluation, difficulty
│   │   ├── api/            # API routes and request schemas
│   │   ├── game/           # Board and game rules
│   │   ├── services/       # Game management and AI dispatch
│   │   └── main.py         # FastAPI entry point
│   ├── tests/              # Backend automated tests
│   ├── .venv/              # Local Python environment (ignored)
│   └── requirements.txt
├── frontend/               # React and Vite application
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
├── package.json            # Unified development startup
├── package-lock.json       # Root development dependencies
├── .gitignore
└── README.md
```

## Team

| Role | Team Member | Primary Responsibilities |
|------|-------------|--------------------------|
| R01 | Diego Salas | System architecture, FastAPI backend, Minimax with Alpha-Beta Pruning, integration and metrics |
| R02 | April Perez | React frontend, gameplay interface, game rules and accessibility |
| R03 | Jose Hidalgo | Monte Carlo Tree Search, simulations, evaluation and testing |

**CPSC 481 — Artificial Intelligence | Fall 2026**
