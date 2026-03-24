// Copyright 2026. All Rights Reserved.

#include "GameplayTagManager.h"

bool UGameplayTagManager::IsTagValid(FGameplayTag Tag) const
{
    return Tag.IsValid();
}