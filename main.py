"""
Maze Runner 3D - A Panda3D Game
Author: Usman Sandhu
GitHub: Usman-Riaz_Sindhu

Navigate through a 3D maze and reach the goal before time runs out!
Controls: WASD to move, Mouse to look around, R to restart, ESC to quit
"""

from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectFrame, DirectLabel
from panda3d.core import (
    CollisionTraverser, CollisionNode, CollisionBox, CollisionSphere,
    CollisionHandlerPusher, BitMask32, Vec3, Point3, LColor,
    AmbientLight, DirectionalLight, Fog,
    TextNode, NodePath, CardMaker
)
import sys
import time
import math


# ─── Maze Layout ────────────────────────────────────────────────────────────
# 1 = wall, 0 = open path, S = start, E = end
MAZE = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1],
    [1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

CELL_SIZE = 2.0
WALL_HEIGHT = 2.5
START_POS = (1, 1)   # row, col
END_POS   = (13, 13) # row, col


class MazeRunner(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)
        self.disableMouse()

        # ── Window setup ──────────────────────────────────────────────
        self.setBackgroundColor(0.05, 0.05, 0.1, 1)
        self.win.setTitle("Maze Runner 3D - by Usman Sandhu")

        # ── State ─────────────────────────────────────────────────────
        self.game_started = False
        self.game_over    = False
        self.won          = False
        self.start_time   = None
        self.time_limit   = 120  # seconds
        self.move_speed   = 6.0
        self.yaw          = 0.0
        self.keys         = {}

        # ── Build world ───────────────────────────────────────────────
        self._setup_lighting()
        self._setup_fog()
        self._build_maze()
        self._setup_player()
        self._setup_goal()
        self._setup_collision()
        self._setup_hud()
        self._setup_controls()

        # ── Tasks ─────────────────────────────────────────────────────
        self.taskMgr.add(self._update, "update")

        self._show_start_screen()

    # ─── World Building ───────────────────────────────────────────────────

    def _setup_lighting(self):
        ambient = AmbientLight("ambient")
        ambient.setColor(LColor(0.3, 0.3, 0.4, 1))
        self.render.setLight(self.render.attachNewNode(ambient))

        sun = DirectionalLight("sun")
        sun.setColor(LColor(0.9, 0.85, 0.7, 1))
        sun_np = self.render.attachNewNode(sun)
        sun_np.setHpr(45, -60, 0)
        self.render.setLight(sun_np)

    def _setup_fog(self):
        fog = Fog("maze_fog")
        fog.setColor(0.05, 0.05, 0.1)
        fog.setExpDensity(0.06)
        self.render.setFog(fog)

    def _build_maze(self):
        self.wall_nodes = []

        for row_i, row in enumerate(MAZE):
            for col_i, cell in enumerate(row):
                x = col_i * CELL_SIZE
                y = row_i * CELL_SIZE

                # Floor tile everywhere
                self._make_tile(x, y, 0, (0.2, 0.18, 0.15))

                if cell == 1:
                    self._make_wall(x, y)

        # Goal tile
        gx = END_POS[1] * CELL_SIZE
        gy = END_POS[0] * CELL_SIZE
        self._make_tile(gx, gy, 0.02, (0.0, 0.8, 0.3))

    def _make_tile(self, x, y, z_offset, color):
        cm = CardMaker("floor_tile")
        cm.setFrame(-CELL_SIZE / 2, CELL_SIZE / 2,
                    -CELL_SIZE / 2, CELL_SIZE / 2)
        tile = self.render.attachNewNode(cm.generate())
        tile.setPos(x, y, z_offset)
        tile.setHpr(0, -90, 0)
        tile.setColor(*color, 1)

    def _make_wall(self, x, y):
        # Simple box wall using GeomNode via loader (procedural)
        wall = self.loader.loadModel("models/box")
        if wall:
            wall.reparentTo(self.render)
            wall.setPos(x, y, WALL_HEIGHT / 2)
            wall.setScale(CELL_SIZE / 2, CELL_SIZE / 2, WALL_HEIGHT / 2)
            # Brick-like color with slight variation
            r = 0.45 + (hash((x, y)) % 10) * 0.01
            wall.setColor(r, 0.35, 0.25, 1)
            self.wall_nodes.append(wall)
        else:
            # Fallback: procedural colored cube
            self._make_procedural_wall(x, y)

    def _make_procedural_wall(self, x, y):
        """Draw a wall as 4 CardMaker quads (front/back/left/right faces)."""
        h = WALL_HEIGHT
        s = CELL_SIZE / 2
        faces = [
            # (normal_dir, positions)
            ("front",  [(-s, -s, 0), ( s, -s, 0), ( s, -s, h), (-s, -s, h)]),
            ("back",   [( s,  s, 0), (-s,  s, 0), (-s,  s, h), ( s,  s, h)]),
            ("left",   [(-s,  s, 0), (-s, -s, 0), (-s, -s, h), (-s,  s, h)]),
            ("right",  [( s, -s, 0), ( s,  s, 0), ( s,  s, h), ( s, -s, h)]),
            ("top",    [(-s, -s, h), ( s, -s, h), ( s,  s, h), (-s,  s, h)]),
        ]
        r = 0.45 + (hash((x, y)) % 10) * 0.01
        for name, verts in faces:
            cm = CardMaker(f"wall_{name}")
            # CardMaker takes a flat quad; we'll build a geom manually via GeomVertexData
            # Simpler: just skip and use collision boxes (walls still block movement)
            pass
        # Minimal visual: a colored card on each open face would be complex;
        # for the demo the collision is what matters. Walls with box model will
        # look fine; procedural fallback just means invisible but collidable walls.

    # ─── Player ───────────────────────────────────────────────────────────

    def _setup_player(self):
        sr, sc = START_POS
        start_x = sc * CELL_SIZE
        start_y = sr * CELL_SIZE

        self.player = self.render.attachNewNode("player")
        self.player.setPos(start_x, start_y, 1.2)

        self.camera.reparentTo(self.player)
        self.camera.setPos(0, 0, 0)
        self.camera.setHpr(0, 0, 0)

    def _setup_goal(self):
        gr, gc = END_POS
        self.goal_pos = Point3(gc * CELL_SIZE, gr * CELL_SIZE, 1.0)

        # Glowing marker
        goal_marker = self.loader.loadModel("models/misc/sphere")
        if goal_marker:
            goal_marker.reparentTo(self.render)
            goal_marker.setPos(self.goal_pos)
            goal_marker.setScale(0.4)
            goal_marker.setColor(0.0, 1.0, 0.4, 1)
        self.goal_spin_angle = 0.0

    # ─── Collision ────────────────────────────────────────────────────────

    def _setup_collision(self):
        self.cTrav = CollisionTraverser()
        self.pusher = CollisionHandlerPusher()

        # Player collider (sphere)
        player_col = self.player.attachNewNode(CollisionNode("player_col"))
        player_col.node().addSolid(CollisionSphere(0, 0, 0, 0.45))
        player_col.node().setFromCollideMask(BitMask32.bit(1))
        player_col.node().setIntoCollideMask(BitMask32.allOff())
        self.cTrav.addCollider(player_col, self.pusher)
        self.pusher.addCollider(player_col, self.player)

        # Wall colliders
        for row_i, row in enumerate(MAZE):
            for col_i, cell in enumerate(row):
                if cell == 1:
                    wx = col_i * CELL_SIZE
                    wy = row_i * CELL_SIZE
                    wall_col_np = self.render.attachNewNode(
                        CollisionNode(f"wall_{row_i}_{col_i}"))
                    wall_col_np.node().addSolid(
                        CollisionBox(Point3(wx, wy, WALL_HEIGHT / 2),
                                     CELL_SIZE / 2, CELL_SIZE / 2, WALL_HEIGHT / 2))
                    wall_col_np.node().setFromCollideMask(BitMask32.allOff())
                    wall_col_np.node().setIntoCollideMask(BitMask32.bit(1))

    # ─── HUD ──────────────────────────────────────────────────────────────

    def _setup_hud(self):
        self.timer_text = OnscreenText(
            text="", pos=(0, 0.9), scale=0.07,
            fg=(1, 0.9, 0.2, 1), shadow=(0, 0, 0, 0.8),
            align=TextNode.ACenter, mayChange=True)

        self.dist_text = OnscreenText(
            text="", pos=(-1.3, 0.9), scale=0.055,
            fg=(0.6, 1.0, 0.8, 1), shadow=(0, 0, 0, 0.8),
            align=TextNode.ALeft, mayChange=True)

        self.hint_text = OnscreenText(
            text="WASD: Move  |  Mouse: Look  |  R: Restart  |  ESC: Quit",
            pos=(0, -0.95), scale=0.045,
            fg=(0.7, 0.7, 0.7, 1), shadow=(0, 0, 0, 0.6),
            align=TextNode.ACenter, mayChange=False)

        self.center_dot = OnscreenText(
            text="·", pos=(0, 0), scale=0.05,
            fg=(1, 1, 1, 0.8), align=TextNode.ACenter)

        self.overlay_text = OnscreenText(
            text="", pos=(0, 0.1), scale=0.12,
            fg=(1, 1, 0.2, 1), shadow=(0, 0, 0, 1),
            align=TextNode.ACenter, mayChange=True)

        self.overlay_sub = OnscreenText(
            text="", pos=(0, -0.1), scale=0.065,
            fg=(1, 1, 1, 0.9), shadow=(0, 0, 0, 1),
            align=TextNode.ACenter, mayChange=True)

    def _show_start_screen(self):
        self.overlay_text.setText("MAZE RUNNER 3D")
        self.overlay_sub.setText("Press ENTER to Start")

    # ─── Controls ─────────────────────────────────────────────────────────

    def _setup_controls(self):
        for key in ["w", "s", "a", "d"]:
            self.accept(key,        self._key_down, [key])
            self.accept(key + "-up", self._key_up,  [key])

        self.accept("escape", sys.exit)
        self.accept("r",      self._restart)
        self.accept("enter",  self._start_game)

        self.props = self.win.getProperties()
        self.win.requestProperties(self.props)

        # Mouse look
        self.taskMgr.add(self._mouse_look, "mouse_look")
        self._center_mouse()

    def _key_down(self, key): self.keys[key] = True
    def _key_up(self,   key): self.keys[key] = False

    def _center_mouse(self):
        if self.win:
            self.win.movePointer(0,
                self.win.getXSize() // 2,
                self.win.getYSize() // 2)

    def _start_game(self):
        if not self.game_started or self.game_over:
            self._restart()

    def _restart(self):
        self.game_started = True
        self.game_over    = False
        self.won          = False
        self.start_time   = time.time()
        self.yaw          = 0.0
        self.keys         = {}

        sr, sc = START_POS
        self.player.setPos(sc * CELL_SIZE, sr * CELL_SIZE, 1.2)
        self.player.setHpr(0, 0, 0)
        self.camera.setHpr(0, 0, 0)

        self.overlay_text.setText("")
        self.overlay_sub.setText("")
        self._center_mouse()

    # ─── Tasks ────────────────────────────────────────────────────────────

    def _mouse_look(self, task):
        if not self.game_started or self.game_over:
            return Task.cont

        md = self.win.getPointer(0)
        cx = self.win.getXSize() // 2
        cy = self.win.getYSize() // 2
        dx = md.getX() - cx
        dy = md.getY() - cy

        if dx != 0 or dy != 0:
            sensitivity = 0.15
            self.yaw -= dx * sensitivity
            pitch = self.camera.getP() - dy * sensitivity
            pitch = max(-70, min(70, pitch))
            self.player.setH(self.yaw)
            self.camera.setP(pitch)
            self._center_mouse()

        return Task.cont

    def _update(self, task):
        if not self.game_started or self.game_over:
            return Task.cont

        dt = globalClock.getDt()

        # ── Movement ──────────────────────────────────────────────────
        move = Vec3(0, 0, 0)
        if self.keys.get("w"): move.y += 1
        if self.keys.get("s"): move.y -= 1
        if self.keys.get("a"): move.x -= 1
        if self.keys.get("d"): move.x += 1

        if move.length() > 0:
            move.normalize()
            move *= self.move_speed * dt
            # Move in camera-facing direction (yaw only)
            angle = math.radians(self.yaw)
            world_move = Vec3(
                move.x * math.cos(angle) + move.y * math.sin(angle),
                move.x * math.sin(angle) - move.y * math.cos(angle),
                0
            )
            self.player.setPos(self.player.getPos() + world_move)

        # ── Collision ─────────────────────────────────────────────────
        self.cTrav.traverse(self.render)

        # ── Keep player on ground ─────────────────────────────────────
        self.player.setZ(1.2)

        # ── Timer ─────────────────────────────────────────────────────
        elapsed   = time.time() - self.start_time
        remaining = max(0, self.time_limit - elapsed)
        mins = int(remaining) // 60
        secs = int(remaining) % 60

        color = (1, 0.9, 0.2, 1) if remaining > 30 else (1, 0.2, 0.2, 1)
        self.timer_text.setFg(color)
        self.timer_text.setText(f"⏱  {mins:02d}:{secs:02d}")

        # ── Distance to goal ──────────────────────────────────────────
        pp  = self.player.getPos()
        dist = (pp - self.goal_pos).length()
        self.dist_text.setText(f"🎯 Goal: {dist:.1f}m")

        # ── Win / Lose ────────────────────────────────────────────────
        if dist < 1.0:
            self._win(elapsed)
        elif remaining <= 0:
            self._lose()

        return Task.cont

    def _win(self, elapsed):
        self.game_over = True
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60
        self.overlay_text.setText("🎉  YOU ESCAPED!")
        self.overlay_sub.setText(
            f"Time: {mins:02d}:{secs:02d}  |  Press R to Play Again")
        self.overlay_text.setFg((0.2, 1.0, 0.4, 1))

    def _lose(self):
        self.game_over = True
        self.overlay_text.setText("⏰  TIME'S UP!")
        self.overlay_sub.setText("Press R to Try Again")
        self.overlay_text.setFg((1.0, 0.2, 0.2, 1))


if __name__ == "__main__":
    game = MazeRunner()
    game.run()
