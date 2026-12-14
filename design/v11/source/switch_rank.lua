-- V11 preparation helper. Not yet runtime-tested in Garry's Mod.
-- Each of the requested 17 independent bodygroups contains a LEFT+RIGHT pair.
-- Call on server with a valid entity after the diagnostic model is compiled.
function GroennerlandSetRank(ent, rank)
    if not IsValid(ent) then return false, "invalid entity" end
    if not isnumber(rank) or rank ~= math.floor(rank) or rank < 0 or rank > 16 then
        return false, "rank must be an integer from 0 to 16"
    end
    local groups = {}
    for i = 0, 16 do
        local id = ent:FindBodygroupByName(string.format("epaulette_%02d", i))
        if id < 0 then return false, "missing epaulette bodygroup" end
        groups[i] = id
    end
    for i = 0, 16 do
        local state
        if i == 0 then state = rank == 0 and 0 or 1
        else state = rank == i and 1 or 0 end
        ent:SetBodygroup(groups[i], state)
    end
    return true
end
