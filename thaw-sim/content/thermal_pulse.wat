(module
  ;; A developer-provided guest that adds one thermal buffer unit per tick.
  ;; The host supplies only the selected lane's buffer and saved continuation.
  (func (export "tick") (param i64 i32 i32) (result i64)
    (i64.or
      (i64.shl
        (i64.extend_i32_s (i32.add (local.get 2) (i32.const 1)))
        (i64.const 32))
      (i64.extend_i32_u (i32.const 1000)))))
