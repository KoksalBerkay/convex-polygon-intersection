import Init
namespace ConvexIntersectionChecks

def area (x y u v s t : Int) : Int := (u-x)*(t-y)-(v-y)*(s-x)
theorem positiveTurn : area 1 0 0 1 (-1) 0 = 2 := by decide
theorem originInside : area 1 0 0 1 0 0 = 1 := by decide

def dual (xa ya xb yb : Int) := (yb-ya,xa-xb,xa*yb-ya*xb)
theorem adjacentNormal : dual 5 0 0 5 = (5,5,25) := by decide
theorem changedCornerLeft : dual 0 (-5) 6 0 = (5,-6,30) := by decide
theorem changedCornerRight : dual 6 0 0 5 = (5,6,30) := by decide
theorem unchangedCorner : dual 0 5 (-5) 0 = (-5,5,25) := by decide
theorem comparisonCrossProduct : (15 : Int)*4 < 17*5 := by decide

#print axioms positiveTurn
#print axioms originInside
#print axioms adjacentNormal
#print axioms changedCornerLeft
#print axioms changedCornerRight
#print axioms unchangedCorner
#print axioms comparisonCrossProduct

/-- With P' at the origin, R=(r,y), Q=(q,z), and the old sight line
of slope a/d and intercept -e/d, the slope to R is at most that to Q.
This is the cleared-denominator comparison for integral coordinates. -/
theorem fingerComparison (r q y z a d e : Int)
    (hr : 0 < r) (hq : r ≤ q) (hd : 0 < d) (he : 0 ≤ e)
    (hR : d*y ≤ a*r-e) (hQ : d*z = a*q-e) : y*q ≤ z*r := by
  have h₁ := Int.mul_le_mul_of_nonneg_right hR (by omega : 0 ≤ q)
  have h₂ := Int.mul_le_mul_of_nonneg_left hq he
  have h₃ : d*(y*q) ≤ d*(z*r) := by
    calc
      d*(y*q) = d*y*q := by grind
      _ ≤ (a*r-e)*q := h₁
      _ = a*r*q-e*q := by grind
      _ ≤ a*r*q-e*r := by omega
      _ = (a*q-e)*r := by grind
      _ = d*(z*r) := by rw [← hQ, Int.mul_assoc]
  exact Int.le_of_mul_le_mul_left h₃ hd

#print axioms fingerComparison
end ConvexIntersectionChecks
