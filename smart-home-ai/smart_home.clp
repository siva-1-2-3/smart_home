;; ============================================================
;; SMART HOME ENERGY OPTIMIZATION EXPERT SYSTEM (ADVANCED)
;; Multi-room + Priority Rules + Scheduling + Energy Saving
;; ============================================================

(deftemplate room-state
  (slot room)              ;; hall / bedroom / kitchen / study
  (slot occupancy)         ;; occupied / empty
  (slot temperature)       ;; low / normal / high
  (slot light)             ;; bright / dark
  (slot time)              ;; morning / day / evening / night
  (slot device)            ;; all devices in that room
)

(deftemplate action
  (slot room)
  (slot appliance)
  (slot priority)  ;; critical / moderate / low
  (slot state)
)

;; ============================================================
;; PRIORITY LEVELS
;; ============================================================

;; Critical > Moderate > Low
;; Higher salience = higher priority

;; SAFETY FIRST: Critical Priority
(defrule emergency-ac-off-high-heat
  (declare (salience 200))
  (room-state (room ?r) (temperature high) (occupancy empty))
  =>
  (assert (action (room ?r) (appliance ac) (priority critical) (state off)))
)

;; Prevent electricity wastage in empty rooms
(defrule auto-shutdown-empty
  (declare (salience 180))
  (room-state (room ?r) (occupancy empty))
  =>
  (assert (action (room ?r) (appliance all) (priority critical) (state off)))
)

;; ============================================================
;; MODERATE PRIORITY RULES
;; ============================================================

;; Fan operation logic
(defrule fan-on-high-temp
  (declare (salience 100))
  (room-state (room ?r) (temperature high) (occupancy occupied))
  =>
  (assert (action (room ?r) (appliance fan) (priority moderate) (state on)))
)

(defrule fan-off-low-temp
  (declare (salience 80))
  (room-state (room ?r) (temperature low))
  =>
  (assert (action (room ?r) (appliance fan) (priority moderate) (state off)))
)

;; Lighting logic
(defrule lights-off-morning
  (declare (salience 90))
  (room-state (room ?r) (time morning))
  =>
  (assert (action (room ?r) (appliance light) (priority moderate) (state off)))
)

(defrule lights-on-evening
  (declare (salience 85))
  (room-state (room ?r) (time evening) (light dark))
  =>
  (assert (action (room ?r) (appliance light) (priority moderate) (state on)))
)

;; AC logic
(defrule ac-on-high-temp
  (declare (salience 95))
  (room-state (room ?r) (temperature high) (occupancy occupied))
  =>
  (assert (action (room ?r) (appliance ac) (priority moderate) (state on)))
)

;; Night comfort rule
(defrule ac-low-power-night
  (declare (salience 70))
  (room-state (room ?r) (time night) (temperature normal))
  =>
  (assert (action (room ?r) (appliance ac) (priority moderate) (state lowpower)))
)

;; ============================================================
;; LOW PRIORITY: Energy Saving Suggestions
;; ============================================================

(defrule suggest-window-open
  (declare (salience 30))
  (room-state (room ?r) (temperature normal) (occupancy occupied))
  =>
  (assert (action (room ?r) (appliance suggestion) (priority low) (state "Consider opening windows for natural ventilation.")))
)

(defrule suggest-lights-off
  (declare (salience 20))
  (room-state (room ?r) (light bright) (occupancy occupied))
  =>
  (assert (action (room ?r) (appliance suggestion) (priority low) (state "Switch off lights to save energy.")))
)

(defrule suggest-reduce-ac
  (declare (salience 10))
  (room-state (room ?r) (temperature high))
  =>
  (assert (action (room ?r) (appliance suggestion) (priority low) (state "Reduce AC usage to save energy.")))
)

;; ============================================================
;; Default OFF rule (ONLY if nothing else triggered)
;; ============================================================

(defrule default-off
  (declare (salience -10))
  (room-state (room ?r))
  =>
  (assert (action (room ?r) (appliance general) (priority low) (state off)))
)
