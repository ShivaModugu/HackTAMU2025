import React, { useState, useEffect } from "react";
import { Card, CardContent, Button, Input, Label, Alert, AlertDescription, Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/Components.tsx";
import { MessageSquare, Send, X } from "lucide-react";

const BASE_APY = 0.013;
const DOWN_PAYMENT_RATE = 0.1;
const INCLUDED_ANNUAL_MILEAGE = 15000;
const ANNUAL_MILEAGE_MAX = 50000;
const EXCESS_MILEAGE_RATE = 0.10;

const EnhancedCalculator = () => {
  const [calculatorType, setCalculatorType] = useState("finance");
  const [chatOpen, setChatOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState("");
  const [filteredCar, setFilteredCar] = useState(null);
  const [loadError, setLoadError] = useState("");
  const [financialInfo, setFinancialInfo] = useState({
    monthlyIncome: 0,
    otherDebts: 0,
    creditScore: 650,
  });
  const [vehicleInfo, setVehicleInfo] = useState({
    downPayment: 0,
    term: 72,
    mileageAllowance: 12000,
    residualValue: 50,
  });

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const skuId = params.get('id');
    if (!skuId) {
      setLoadError("No vehicle was selected.");
      return;
    }

    let active = true;
    const fetchVehicle = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/vehicle/details", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ Sku_ids: skuId }),
        });
        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.message || `Vehicle lookup failed (HTTP ${response.status}).`);
        }

        const car = data.Vehicles?.find((vehicle) => Number(vehicle.SKU_ID) === Number(skuId));
        if (!car || !Number.isFinite(Number(car.Starting_Price))) {
          throw new Error("The selected vehicle or its starting price could not be found.");
        }
        if (active) {
          const startingPrice = Number(car.Starting_Price);
          setFilteredCar({ ...car, Starting_Price: startingPrice });
          setVehicleInfo((current) => ({
            ...current,
            downPayment: startingPrice * DOWN_PAYMENT_RATE,
          }));
        }
      } catch (error) {
        console.error("Error loading selected vehicle:", error);
        if (active) {
          setLoadError(error.message || "Unable to load the selected vehicle.");
        }
      }
    };

    fetchVehicle();
    return () => {
      active = false;
    };
  }, []);

  const generateAIAdvice = (dti, type) => {
    if (!financialInfo.monthlyIncome) return "Please enter your monthly income for personalized advice.";
    
    let advice = "";
    if (dti > 0.43) {
      advice = `This ${type} payment would put your debt-to-income ratio above recommended levels.`;
    } else if (dti > 0.36) {
      advice = `While this ${type} payment is possible, consider increasing your down payment.`;
    } else {
      advice = `This ${type} payment appears manageable based on your financial situation.`;
    }
    if (type === "lease") {
      advice += ` Consider if the ${vehicleInfo.mileageAllowance} annual mileage allowance suits your needs.`;
    }
    return advice;
  };

  const termMonths = Number(vehicleInfo.term);
  const downPaymentAmount = Number(vehicleInfo.downPayment);
  const mileageAllowance = Number(vehicleInfo.mileageAllowance);
  const validPaymentInputs = filteredCar
    && Number.isInteger(termMonths)
    && termMonths > 0
    && String(vehicleInfo.downPayment).trim() !== ""
    && Number.isFinite(downPaymentAmount)
    && downPaymentAmount >= 0
    && downPaymentAmount <= filteredCar.Starting_Price
    && (calculatorType !== "lease"
      || (Number.isFinite(mileageAllowance)
        && Number.isInteger(mileageAllowance)
        && mileageAllowance >= 0
        && mileageAllowance <= ANNUAL_MILEAGE_MAX));
  const monthlyRate = Math.pow(1 + BASE_APY, 1 / 12) - 1;
  let monthlyPayment = null;

  if (validPaymentInputs && calculatorType === "finance") {
    const loanAmount = filteredCar.Starting_Price - downPaymentAmount;
    monthlyPayment = (loanAmount * monthlyRate)
      / (1 - Math.pow(1 + monthlyRate, -termMonths));
  } else if (validPaymentInputs) {
    const residualAmount = (filteredCar.Starting_Price * vehicleInfo.residualValue) / 100;
    const adjustedPrice = filteredCar.Starting_Price - downPaymentAmount;
    const depreciation = (adjustedPrice - residualAmount) / termMonths;
    const financeFee = (adjustedPrice + residualAmount) * monthlyRate;
    monthlyPayment = depreciation + financeFee;
  }

  const excessMileage = Math.max(mileageAllowance - INCLUDED_ANNUAL_MILEAGE, 0);
  const leaseYears = termMonths / 12;
  const termExcessMileage = excessMileage * leaseYears;
  const mileageCost = termExcessMileage * EXCESS_MILEAGE_RATE;
  const totalCost = calculatorType === "lease" && monthlyPayment !== null
    ? downPaymentAmount + (monthlyPayment * termMonths) + mileageCost
    : null;
  const payment = monthlyPayment === null ? null : monthlyPayment.toFixed(2);
  const debtToIncome = monthlyPayment === null
    ? null
    : (monthlyPayment + financialInfo.otherDebts)
      / (financialInfo.monthlyIncome || 1);
  const aiAdvice = monthlyPayment === null
    ? null
    : generateAIAdvice(debtToIncome, calculatorType);

  const handleChatSubmit = () => {
    if (!currentMessage.trim()) return;
    const userMessage = { type: "user", content: currentMessage };
    const aiResponse = { type: "ai", content: generateChatResponse(currentMessage) };
    setMessages([...messages, userMessage, aiResponse]);
    setCurrentMessage("");
  };

  const generateChatResponse = (question) => {
    const responses = {
      lease: "Leasing typically offers lower monthly payments but includes mileage restrictions and you won't own the vehicle.",
      finance: "Financing allows you to own the vehicle and build equity, though monthly payments are usually higher than leasing.",
      credit: "Higher credit scores typically qualify you for better interest rates. We recommend a score of 660+ for optimal rates.",
      downpayment: "A larger down payment reduces your monthly payments and may help you qualify for better rates.",
    };
    
    const lowerQuestion = question.toLowerCase();
    for (const [key, response] of Object.entries(responses)) {
      if (lowerQuestion.includes(key)) return response;
    }
    return "Please ask about leasing, financing, credit requirements, or down payments. I'm here to help!";
  };

  if (!filteredCar) {
    return <div className="p-4">{loadError || "Loading vehicle..."}</div>;
  }

  return (
    <div className="min-h-screen bg-gradient-to-r from-red-600 to-red-900 flex flex-col lg:flex-row">
      <div className="w-full lg:w-1/2 p-4 flex justify-center items-center">
        <img
          src={`/CarImages/${filteredCar.SKU_ID}.png`}
          alt="Vehicle"
          className="w-full max-w-xl rounded-lg shadow-lg"
        />
      </div>

      <div className="w-full lg:w-1/2 p-4 flex justify-center items-center">
        <Card className="w-full max-w-lg text-black bg-white shadow-2xl rounded-3xl">
          <Tabs defaultValue="finance" onValueChange={setCalculatorType}>
            <TabsList className="grid w-full grid-cols-2 mb-6">
              <TabsTrigger value="finance">Finance</TabsTrigger>
              <TabsTrigger value="lease">Lease</TabsTrigger>
            </TabsList>

            <CardContent className="space-y-4 p-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label className="text-sm font-medium text-gray-700">Monthly Income ($)</Label>
                  <Input
                    type="number"
                    value={financialInfo.monthlyIncome}
                    onChange={(e) => setFinancialInfo({...financialInfo, monthlyIncome: Number(e.target.value)})}
                    className="mt-1 border-red-500"
                  />
                </div>
                <div>
                  <Label className="text-sm font-medium text-gray-700">Starting Price ($)</Label>
                  <Input
                    type="number"
                    value={filteredCar.Starting_Price}
                    disabled
                    className="mt-1 border-red-500"
                  />
                </div>
                <div>
                  <Label className="text-sm font-medium text-gray-700">Down Payment ($)</Label>
                  <Input
                    type="number"
                    min="0"
                    max={filteredCar.Starting_Price}
                    step="0.01"
                    value={vehicleInfo.downPayment}
                    onChange={(e) => setVehicleInfo({
                      ...vehicleInfo,
                      downPayment: e.target.value,
                    })}
                    className="mt-1 border-red-500"
                  />
                </div>
                <div>
                  <Label className="text-sm font-medium text-gray-700">Term Length (Months)</Label>
                  <Input
                    type="number"
                    min="1"
                    step="1"
                    value={vehicleInfo.term}
                    onChange={(e) => setVehicleInfo({
                      ...vehicleInfo,
                      term: e.target.value,
                    })}
                    className="mt-1 border-red-500"
                  />
                </div>
                {calculatorType === "lease" && (
                  <div>
                    <Label className="text-sm font-medium text-gray-700">Annual Mileage</Label>
                    <Input
                      type="number"
                      min="0"
                      max={ANNUAL_MILEAGE_MAX}
                      step="1"
                      value={vehicleInfo.mileageAllowance}
                      onChange={(e) => {
                        const enteredMileage = e.target.value === ""
                          ? 0
                          : Number(e.target.value);
                        const safeMileage = Number.isFinite(enteredMileage)
                          ? Math.round(enteredMileage)
                          : 0;
                        setVehicleInfo({
                          ...vehicleInfo,
                          mileageAllowance: Math.min(
                            ANNUAL_MILEAGE_MAX,
                            Math.max(0, safeMileage),
                          ),
                        });
                      }}
                      className="mt-1 border-red-500"
                    />
                    <p className="mt-1 text-xs text-gray-500">
                      15,000 miles included; $0.10 per additional mile/year.
                    </p>
                  </div>
                )}
              </div>
              <p className="text-sm text-gray-600">Financing rate: 1.3% APY</p>

              {!validPaymentInputs && (
                <p className="text-sm text-red-600" role="alert">
                  {calculatorType === "lease"
                    ? "Enter a valid term, down payment, and annual mileage between 0 and 50,000."
                    : "Enter a valid term and a down payment between $0 and the vehicle price."}
                </p>
              )}
              {payment && (
                <div className="mt-4 text-center bg-red-100 p-4 rounded-xl">
                  <p className="text-2xl font-bold text-red-600">${payment}/month</p>
                  {calculatorType === "lease" && (
                    <>
                      {excessMileage > 0 && (
                        <p className="mt-1 text-sm text-red-700">
                          Extra mileage cost: ${mileageCost.toFixed(2)} for {termExcessMileage.toLocaleString()} excess miles over {leaseYears} year(s).
                        </p>
                      )}
                      <p className="mt-1 font-semibold text-red-700">
                        Total lease cost: ${totalCost.toFixed(2)}
                      </p>
                    </>
                  )}
                  {aiAdvice && (
                    <Alert className="mt-2">
                      <AlertDescription>{aiAdvice}</AlertDescription>
                    </Alert>
                  )}
                </div>
              )}
            </CardContent>
          </Tabs>
        </Card>
      </div>

      <div className="fixed bottom-4 left-4 z-50">
        {!chatOpen ? (
          <Button
            onClick={() => setChatOpen(true)}
            className="rounded-full w-12 h-12 md:w-16 md:h-16 bg-red-600 hover:bg-red-700 flex items-center justify-center"
          >
            <MessageSquare className="w-6 h-6 md:w-8 md:h-8" />
          </Button>
        ) : (
          <div className="w-80 md:w-96 h-96 bg-white rounded-lg shadow-xl flex flex-col">
            <div className="p-4 bg-red-600 text-white rounded-t-lg flex justify-between items-center">
              <span>Finance Assistant</span>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setChatOpen(false)}
                className="hover:bg-red-700"
              >
                <X className="w-4 h-4" />
              </Button>
            </div>
            
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`flex ${msg.type === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`rounded-lg p-3 max-w-[80%] ${
                      msg.type === "user" ? "bg-red-600 text-black" : "bg-black"
                    }`}
                  >
                    {msg.content}
                  </div>
                </div>
              ))}
            </div>

            <div className="p-4 border-t flex gap-2">
              <Input
                value={currentMessage}
                onChange={(e) => setCurrentMessage(e.target.value)}
                onKeyPress={(e) => e.key === "Enter" && handleChatSubmit()}
                placeholder="Ask about financing..."
                className="flex-1"
              />
              <Button onClick={handleChatSubmit} className="bg-red-600 hover:bg-red-700">
                <Send className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default EnhancedCalculator;