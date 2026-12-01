-- Create main draggable window (with BackdropTemplate for 16001+ clients)
local frame = CreateFrame("Frame", "SimpleUITogglerFrame", UIParent, "BackdropTemplate")
frame:SetSize(290, 535)
frame:SetPoint("CENTER")
frame:SetBackdrop({
    bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background",
    edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
    tile = true, tileSize = 32, edgeSize = 32,
    insets = { left = 8, right = 8, top = 8, bottom = 8 }
})
frame:SetMovable(true)
frame:EnableMouse(true)
frame:RegisterForDrag("LeftButton")
frame:SetScript("OnDragStart", frame.StartMoving)
frame:SetScript("OnDragStop", frame.StopMovingOrSizing)
frame:SetFrameStrata("DIALOG")

-- Title text (Large font for readability on 32-inch screen)
local title = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalLarge")
title:SetPoint("TOP", 0, -16)
title:SetText("UI Element Toggler")

-- Close button (X) in top right
local closeBtn = CreateFrame("Button", nil, frame, "UIPanelCloseButton")
closeBtn:SetPoint("TOPRIGHT", -6, -6)

-- Verified working list of UI elements (using stable keys for SavedVariables)
local items = {
    { key = "minimap",      label = "Minimap",       frames = { "MinimapCluster" } },
    { key = "chat",         label = "Chat Frame",    frames = { "ChatFrame1", "ChatFrame1Tab", "GeneralDockManager", "QuickJoinToastButton", "ChatFrameChannelButton", "ChatFrameMenuButton" } },
    { key = "quest",        label = "Quest Tracker", frames = { "QuestObjectiveTracker" } },
    { key = "bar1",         label = "Action Bar 1",  frames = { "MainActionBar", "MainMenuBar" } },
    { key = "bar2",         label = "Action Bar 2",  frames = { "MultiBarBottomLeft" } },
    { key = "bar3",         label = "Action Bar 3",  frames = { "MultiBarBottomRight" } },
    { key = "petbar",       label = "Pet Bar",       frames = { "PetActionBar", "PetActionBarFrame" } },
    { key = "stances",      label = "Stances",       frames = { "StanceBar", "StanceBarFrame" } },
    { key = "menu",         label = "Menu",          frames = { "MicroMenuContainer", "MicroButtonAndBagsBar" } },
    { key = "bags",         label = "Bags",          frames = { "BagsBar" } },
}

local checkboxes = {}

-- Create a checkbox for each item
for i, item in ipairs(items) do
    local cb = CreateFrame("CheckButton", "SimpleUITogglerCB" .. i, frame, "UICheckButtonTemplate")
    cb:SetSize(30, 30)
    cb:SetPoint("TOPLEFT", 22, -45 - (i - 1) * 34)
    cb:SetChecked(true)

    local text = _G[cb:GetName() .. "Text"]
    text:SetFontObject("GameFontNormalLarge")
    text:SetText("  " .. item.label)
    text:SetTextColor(1, 1, 1)

    cb.itemData = item
    checkboxes[i] = cb

    -- Save checkbox state whenever clicked
    cb:SetScript("OnClick", function(self)
        if SimpleUITogglerDB and SimpleUITogglerDB.checked then
            SimpleUITogglerDB.checked[item.key] = self:GetChecked() and true or false
        end
    end)
end

-- ==========================================
-- UI Scale Slider (70% to 115%)
-- ==========================================
local scaleSlider = CreateFrame("Slider", "SimpleUITogglerScaleSlider", frame, "OptionsSliderTemplate")
scaleSlider:SetWidth(220)
scaleSlider:SetHeight(20)
scaleSlider:SetPoint("BOTTOM", 0, 76)
scaleSlider:SetMinMaxValues(70, 115)
scaleSlider:SetValueStep(1)
scaleSlider:SetObeyStepOnDrag(true)

local sliderText = _G[scaleSlider:GetName() .. "Text"]
sliderText:SetFontObject("GameFontNormalLarge")

local sliderLow = _G[scaleSlider:GetName() .. "Low"]
sliderLow:SetFontObject("GameFontNormal")
sliderLow:SetText("70%")

local sliderHigh = _G[scaleSlider:GetName() .. "High"]
sliderHigh:SetFontObject("GameFontNormal")
sliderHigh:SetText("115%")

local function ApplyUIScale(pct)
    pct = math.max(70, math.min(115, math.floor(pct + 0.5)))
    scaleSlider:SetValue(pct)
    sliderText:SetText("UI Scale: " .. pct .. "%")
    local newScale = pct / 100
    SetCVar("useUiScale", "1")
    SetCVar("uiscale", tostring(newScale))
    UIParent:SetScale(newScale)
    if SimpleUITogglerDB then
        SimpleUITogglerDB.uiScale = pct
    end
end

-- Update label live while dragging
scaleSlider:SetScript("OnValueChanged", function(self, value)
    local pct = math.floor(value + 0.5)
    sliderText:SetText("UI Scale: " .. pct .. "%")
end)

-- Apply and save UI Scale when mouse button is released
scaleSlider:SetScript("OnMouseUp", function(self)
    ApplyUIScale(self:GetValue())
end)

-- ==========================================
-- Helper Functions & Toggle Button
-- ==========================================
local function IsGroupShown(frameNames)
    for _, name in ipairs(frameNames) do
        local f = _G[name]
        if f and f:IsShown() then
            return true
        end
    end
    return false
end

local function SetGroupShown(frameNames, show)
    if InCombatLockdown() then return end
    for _, name in ipairs(frameNames) do
        local f = _G[name]
        if f then
            if show then
                f:Show()
            else
                f:Hide()
            end
        end
    end
end

-- "Toggle On/Off" Button at the bottom
local toggleBtn = CreateFrame("Button", "SimpleUITogglerButton", frame, "UIPanelButtonTemplate")
toggleBtn:SetSize(190, 36)
toggleBtn:SetPoint("BOTTOM", 0, 18)
toggleBtn:SetNormalFontObject("GameFontNormalLarge")
toggleBtn:SetText("Toggle On/Off")

toggleBtn:SetScript("OnClick", function()
    if InCombatLockdown() then
        print("|cffff5555SimpleUIToggler:|r Cannot toggle protected bars while in combat.")
        return
    end

    local anyVisible = false
    for _, cb in ipairs(checkboxes) do
        if cb:GetChecked() and IsGroupShown(cb.itemData.frames) then
            anyVisible = true
            break
        end
    end

    local targetState = not anyVisible
    for _, cb in ipairs(checkboxes) do
        if cb:GetChecked() then
            SetGroupShown(cb.itemData.frames, targetState)
            if SimpleUITogglerDB and SimpleUITogglerDB.visible then
                SimpleUITogglerDB.visible[cb.itemData.key] = targetState
            end
        end
    end
end)

-- ==========================================
-- Restore Saved States on Login / Reload
-- ==========================================
local function RestoreSavedStates()
    SimpleUITogglerDB = SimpleUITogglerDB or {}
    SimpleUITogglerDB.checked = SimpleUITogglerDB.checked or {}
    SimpleUITogglerDB.visible = SimpleUITogglerDB.visible or {}

    -- Restore checkbox states
    for _, cb in ipairs(checkboxes) do
        local key = cb.itemData.key
        if SimpleUITogglerDB.checked[key] == nil then
            SimpleUITogglerDB.checked[key] = true
        end
        cb:SetChecked(SimpleUITogglerDB.checked[key])
    end

    -- Restore UI Scale
    local savedScale = SimpleUITogglerDB.uiScale
    if not savedScale then
        savedScale = math.floor((UIParent:GetScale() * 100) + 0.5)
        if savedScale < 70 or savedScale > 115 then
            savedScale = 115
        end
    end
    ApplyUIScale(savedScale)

    -- Restore visibility states after Blizzard finishes initializing frames
    C_Timer.After(0.5, function()
        if InCombatLockdown() then return end
        for _, item in ipairs(items) do
            local key = item.key
            if SimpleUITogglerDB.visible[key] == nil then
                SimpleUITogglerDB.visible[key] = true
            end
            SetGroupShown(item.frames, SimpleUITogglerDB.visible[key])
        end
    end)
end

local eventFrame = CreateFrame("Frame")
eventFrame:RegisterEvent("PLAYER_ENTERING_WORLD")
eventFrame:SetScript("OnEvent", function(self, event)
    if event == "PLAYER_ENTERING_WORLD" then
        RestoreSavedStates()
    end
end)

-- Slash command (/uitoggle) to show or hide this control panel
SLASH_SIMPLEUITOGGLER1 = "/uitoggle"
SlashCmdList["SIMPLEUITOGGLER"] = function()
    if frame:IsShown() then
        frame:Hide()
    else
        frame:Show()
    end
end

