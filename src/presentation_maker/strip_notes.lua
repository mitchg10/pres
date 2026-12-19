-- Drop speaker notes (`::: {.notes}`) so a shared standalone export carries
-- only the slides. Used by `pres export` via its render profile.
function Div(el)
  if el.classes:includes("notes") then
    return {}
  end
end
