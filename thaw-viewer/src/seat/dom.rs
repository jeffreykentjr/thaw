//! The composer's text field on the web (HS-4b, risk R9 of the design): a
//! DOM `<input>` laid over the composer card's note row while the composer
//! is open, so typing, pasting and input methods work as in any page.
//!
//! The field holds the keyboard focus while the composer is open. Its keys
//! come to the viewer through a keydown listener: with the note in focus
//! the field types and only Tab, the up and down arrows, Enter and Esc are
//! passed on; on any other field every key is passed on and the field's
//! own text is left alone. The note is the field's value, read each frame.
//! When the composer closes the field is removed and the canvas takes the
//! focus back.

use std::cell::{Cell, RefCell};
use std::rc::Rc;

use bevy::prelude::*;
use wasm_bindgen::JsCast;
use wasm_bindgen::closure::Closure;
use web_sys::{HtmlElement, HtmlInputElement, KeyboardEvent};

use super::composer::{Field as ComposerField, Key};
use super::controls::{NoteBox, SeatDesk, SeatSpeed, dispatch};
use super::desk::{Intent, Mode};
use super::link::SeatLink;
use super::{SeatRes, SeatWorldRes};

struct NoteField {
    input: HtmlInputElement,
    keys: Rc<RefCell<Vec<(String, bool)>>>,
    note_focused: Rc<Cell<bool>>,
    _on_key: Closure<dyn FnMut(KeyboardEvent)>,
}

thread_local! {
    static FIELD: RefCell<Option<NoteField>> = const { RefCell::new(None) };
}

/// The field's style over the composer's note row, in the glass kit.
fn place(input: &HtmlInputElement, (left, bottom, width, height): (f32, f32, f32, f32)) {
    let _ = input.set_attribute(
        "style",
        &format!(
            "position:fixed;left:{left}px;bottom:{bottom}px;width:{width}px;height:{height}px;\
             box-sizing:border-box;padding:0 8px;margin:0;border:1px solid #8fe3ff;\
             border-radius:3px;background:rgba(10,18,28,.92);color:#eef4f8;\
             font:14px system-ui,sans-serif;outline:none;z-index:10"
        ),
    );
}

fn open(at: (f32, f32, f32, f32)) -> Option<NoteField> {
    let document = web_sys::window()?.document()?;
    let input: HtmlInputElement = document.create_element("input").ok()?.dyn_into().ok()?;
    place(&input, at);
    let _ = input.set_attribute("aria-label", "message note");
    let _ = input.set_attribute("autocomplete", "off");
    let _ = input.set_attribute("spellcheck", "false");
    let keys: Rc<RefCell<Vec<(String, bool)>>> = Rc::default();
    let note_focused = Rc::new(Cell::new(false));
    let (k, f) = (keys.clone(), note_focused.clone());
    let on_key = Closure::<dyn FnMut(KeyboardEvent)>::new(move |e: KeyboardEvent| {
        let key = e.key();
        let nav = matches!(
            key.as_str(),
            "Tab" | "ArrowUp" | "ArrowDown" | "Enter" | "Escape"
        );
        if f.get() && !nav {
            // The note in focus: the field types.
            return;
        }
        e.prevent_default();
        if e.repeat() && matches!(key.as_str(), "Enter" | "Escape") {
            return;
        }
        k.borrow_mut().push((key, e.shift_key()));
    });
    input.set_onkeydown(Some(on_key.as_ref().unchecked_ref()));
    document.body()?.append_child(&input).ok()?;
    let _ = input.focus();
    Some(NoteField {
        input,
        keys,
        note_focused,
        _on_key: on_key,
    })
}

fn close(field: NoteField) {
    field.input.set_onkeydown(None);
    field.input.remove();
    let canvas = web_sys::window()
        .and_then(|w| w.document())
        .and_then(|d| d.get_element_by_id("thaw-canvas"))
        .and_then(|c| c.dyn_into::<HtmlElement>().ok());
    if let Some(c) = canvas {
        let _ = c.focus();
    }
}

/// A key the field passed on, as the composer's intents.
fn intents(key: &str, shift: bool) -> Vec<Intent> {
    let one = |k| vec![Intent::Composer(k)];
    match key {
        "Tab" if shift => one(Key::Prev),
        "Tab" | "ArrowDown" => one(Key::Next),
        "ArrowUp" => one(Key::Prev),
        "ArrowLeft" => one(Key::Left),
        "ArrowRight" => one(Key::Right),
        "Backspace" => one(Key::Backspace),
        "Enter" => vec![Intent::Confirm],
        "Escape" => vec![Intent::Cancel],
        k if k.chars().count() == 1 => k.chars().map(|c| Intent::Composer(Key::Char(c))).collect(),
        _ => Vec::new(),
    }
}

/// Open, feed and close the field with the composer.
pub fn note_field(
    mut seat: ResMut<SeatRes>,
    mut desk: ResMut<SeatDesk>,
    world: Res<SeatWorldRes>,
    speed: Res<SeatSpeed>,
    link: Res<SeatLink>,
    time: Res<Time>,
    note_box: Res<NoteBox>,
) {
    let now = time.elapsed_secs_f64();
    let composing = !seat.read_only
        && seat.end.is_none()
        && desk.mode == Mode::Compose
        && desk.composer.is_some();
    FIELD.with(|slot| {
        let mut slot = slot.borrow_mut();
        // The field waits until the composer's note row has a place.
        if composing
            && slot.is_none()
            && let Some(at) = note_box.0
        {
            *slot = open(at);
        }
        if let (Some(field), Some(at), true) = (slot.as_ref(), note_box.0, note_box.is_changed()) {
            place(&field.input, at);
        }
        if !composing {
            if let Some(field) = slot.take() {
                close(field);
            }
            return;
        }
        let Some(field) = slot.as_ref() else { return };
        let keys: Vec<(String, bool)> = field.keys.borrow_mut().drain(..).collect();
        for (key, shift) in keys {
            for intent in intents(&key, shift) {
                dispatch(
                    intent, shift, true, &mut seat, &mut desk, &world, speed.0, &link, now,
                );
            }
            if desk.mode != Mode::Compose {
                break;
            }
        }
        let Some(c) = desk.composer.as_ref() else {
            return;
        };
        let on_note = c.focused() == ComposerField::Note;
        // Closed Note channels still need a focused keyboard receiver for
        // choice fields, without presenting an editable note box.
        if let Some(at) = note_box.0 {
            place(&field.input, at);
        }
        if !c.note_open {
            let style = field.input.get_attribute("style").unwrap_or_default();
            let _ = field
                .input
                .set_attribute("style", &format!("{style};opacity:0;pointer-events:none"));
        }
        if !on_note {
            let _ = field.input.focus();
        }
        field.note_focused.set(on_note);
        let value = field.input.value();
        if on_note {
            if c.note != value
                && let Some(c) = desk.composer.as_mut()
            {
                c.note = value;
            }
        } else if value != c.note {
            field.input.set_value(&c.note);
        }
    });
}
