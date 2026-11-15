# Play tic-tac-toe (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand at a table. You control them through the robot
service (`## Robot API`).
{{ robot.notes }}

Play tic-tac-toe as the first player against a person, and fill the board together: you place your five rings, the
person places their four crosses, until all nine cells hold a piece. Winning is not required.

1. Place one ring flat in an empty cell.
2. Bring both arms back to their start pose and hold them still.
3. The person then places one cross by hand on an empty cell of their choice and steps back.
4. Wait until the cross lies on the board and the person's hand has left the table. Then place your next ring.

Repeat until the board is full: your fifth ring goes on the last empty cell. You get one episode.

- **The person's turn** comes only when both your arms are back at their start pose and still, and the cells hold
  exactly one ring more than they hold crosses. A ring counts as in a cell when it lies flat on the board and the
  cell's centre dot shows inside its hole. If you place two rings in a row, or leave a ring between cells, the person
  waits. They move within about 15 s; nothing tells you that it is your turn again: watch the cameras.
- **Start pose**: where the arms are when the episode begins. The person judges it by eye: come back to within about
  5 cm of it.
- **Safety**: never move an arm away from its start pose while the person's hand is over the table.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Board**: a black square board, {{ 3 * board.cell_mm / 10 }} cm across and {{ board.thickness_mm / 10 }} cm thick, fixed to the
  table in the middle, just in front of the centre. Yellow lines divide it into a 3 × 3 grid of square cells,
  {{ board.cell_mm / 10 }} cm apart; a small yellow dot marks the centre of each cell.
- **Your rings** ("O"): five yellow rings, {{ pieces.ring_outer_mm }} mm across with a {{ pieces.ring_hole_mm }} mm hole, {{ pieces.thickness_mm }} mm thick,
  lying flat in a left-to-right row between the board and the arms.
- **The person's crosses** ("X"): four yellow crosses, {{ pieces.cross_mm }} mm tip to tip and {{ pieces.thickness_mm }} mm thick, lying
  flat in a row beyond the board. The person stands behind them, at the far side of the table, facing the arms. Leave
  the crosses alone.

## Success
The board is **full** when the episode ends: each of the nine cells holds one piece, ring or cross, lying flat on the
board (not on the table, not on another piece), with its centre less than {{ pieces.ring_hole_mm / 2 }} mm from the cell's
centre dot. For a ring this means the dot shows inside its hole. Your arms need not be back at the end.

- **Failure**:
  - an arm moves away from its start pose while the person's hand is over the table;
  - the board is not full when the episode ends (a piece knocked off a cell or off the board counts against you).

The judges decide from the recordings after the episode. During the episode there is no success signal.
